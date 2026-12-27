# When every server call is a silent no-op

The hardest live bug in a Roblox game is not an error. It is the failure that
reports nothing.

## The mechanism

`RemoteFunction:InvokeServer` against a `RemoteFunction` that has no
`OnServerInvoke` handler **blocks forever**. It does not raise, it does not
return, it does not time out. `pcall` catches *errors*, not *hangs*, so the
caller waits indefinitely and every code path behind it never runs.

Three things produce this: the server bootstrap died before the dispatcher
installed its handler; a DataStore call is hanging so `DataLoaded` never flips
true and the data gate refuses every request; or the client holds a different
`RemoteFunction` instance from the one the server registered.

The signature is unmistakable once you know it: **everything local works and
everything server-backed does nothing.** Panels open, tabs switch, buttons tint
on hover, the close X closes the panel, and the one button that has to talk to
the server does nothing at all, with no error in the client log and no server
log the client can see.

Server `warn()` does not reach the client log. So a server that dies mid-boot
looks exactly like a server that is simply ignoring you.

## Layer 1 - publish the server's boot progress

Mark each bootstrap step. One attribute, one string, readable from the client:

```lua
local bootStage = "map"
local function stage(name: string)
	bootStage = name
	pcall(function()
		workspace:SetAttribute("TgBootStage", name)
	end)
end
stage("map")        -- start
MapBuilder.build()
stage("services")   -- map finished
DataService.start()
stage("dispatcher") -- services wired
-- ... install the Request handler ...
stage("ready")
```

Wrap each service `start()` in the same pattern when the order matters. The
attribute survives the script dying, which is the whole point: a dead script
still leaves its last stage behind.

## Layer 2 - make the client call abandonable

A watchdog cannot interrupt a blocked `pcall`, so the request has to run on a
thread the caller can walk away from:

```lua
local REQUEST_TIMEOUT = 8

function ClientState.request(kind: string, payload: any?): (boolean, any)
	local answered = false
	local resp: any = nil
	task.spawn(function()
		local ok, value = pcall(function()
			return wires.Request:InvokeServer(kind, payload)
		end)
		answered = true
		resp = if ok then value else nil
	end)
	if not answered then task.wait(0) end          -- common case lands here
	local waited = 0
	while not answered and waited < REQUEST_TIMEOUT do
		task.wait(0.1)
		waited += 0.1
	end
	if not answered then
		local boot = workspace:GetAttribute("TgBootStage")
		return false, ("server did not answer (boot stage: %s)"):format(tostring(boot))
	end
	if type(resp) ~= "table" then return false, "network error" end
	return resp.ok == true, resp.result
end
```

The single scheduler turn before the loop keeps the fast path free. One
attempt, not a retry with backoff: the goal is to turn *hangs forever* into
*reports a failure*, and a retry storm against a wedged server is worse than
one honest failure. Put the boot stage in the message or the player and the
verifier cannot tell a dead server from a slow one.

## Layer 3 - bound the DataStore call

The same hang exists one layer down. `GetAsync` can neither return nor raise,
so `pcall` never fires, `DataLoaded` stays false forever, and the dispatcher's
data gate rejects every request with "data not loaded" - a game that looks
fine and does nothing.

```lua
local DATASTORE_TIMEOUT = 10
-- run the call on its own thread with a deadline; on timeout, degrade to
-- in-memory play and mark the session degraded so saves are refused.
```

Degrading is the documented behaviour for a DataStore outage and is far better
than a player who can play nothing. A degraded session must refuse to save;
silently saving over real data with defaults is worse than not saving.

## Reading it from a live client

Extend whatever wire probe the game already has to print the boot stage and the
remote folder's children, and print a build marker at client startup so you
know which code is answering:

```lua
warn("[TG-BUILD] client build <n> (<what changed>)")
```

Verdicts from the stage string:

| Stage | Meaning |
|---|---|
| `map` | died during map build, before any service |
| `services` | died in the service starts |
| `dispatcher` | services up, handler never installed |
| `ready` | server is fully up, so a non-answer is its own doing |

A stage of `ready` plus a request timeout means the bug is in the handler, not
the boot. That distinction is the entire value of the instrumentation.

## Guarding the fix in the headless sim

- A new deadline makes the operation slower. Fixed `pump(N)` counts written
  against the old synchronous call will now sample mid-flight: raise them past
  the deadline plus the retry backoff.
- Compare floored values to floored values. A snapshot floors the number it
  hands the client, so asserting `snapshot >= rawSaved` asks "is 2197 >=
  2197.23" and fails on rounding, not on persistence.
