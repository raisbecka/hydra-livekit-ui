# Implementation Plan: Mixed Turn Detection for LiveKit Agent

## Objective
Enable mixed turn-taking modes:
- Mobile app users: manual push-to-talk (PTT), blocking automatic turn-end until released.
- Phone participants: automatic turn detection (EnglishModel).
- Both can operate simultaneously.

---

## Implementation Steps

1. **Create a Wrapper for EnglishModel**
   - Implement `PTTEnglishModelWrapper` class.
   - Intercept turn-end signals from `EnglishModel`.
   - If PTT is active, buffer turn-end events.
   - On `end_turn` RPC, immediately fire any buffered turn-end event.

2. **Session Initialization**
   - Assign turn detection model per participant:
     - Mobile app: `PTTEnglishModelWrapper`.
     - Phone: standard `EnglishModel`.
   - Ensure session logic supports per-participant turn detection.

3. **RPC Integration**
   - Update `start_turn` and `end_turn` RPC handlers:
     - `start_turn`: set PTT active in wrapper, enable mic.
     - `end_turn`: set PTT inactive, release buffered turn-end, disable mic.

4. **Concurrency Handling**
   - Ensure agent can process turns for both participant types in parallel.
   - Maintain independent state for each participant.
   - Route turn signals to correct participant/session.

5. **State Management**
   - Track PTT state per participant.
   - Ensure no race conditions between manual and automatic turn detection.

---

## Mermaid Diagram

```mermaid
flowchart TD
    subgraph MobileApp[Mobile App User]
        A1[Mic Muted]
        A2[Hold Talk Button]
        A3[start_turn RPC]
        A4[PTT Active]
        A5[Mic Enabled]
        A6[end_turn RPC]
        A7[PTT Inactive]
        A8[Buffered Turn-End Released]
        A9[Mic Muted]
    end
    subgraph Phone[Phone Participant]
        B1[Mic Always Enabled]
        B2[EnglishModel Automatic Detection]
        B3[Turn-End Signal]
    end
    A2 --> A3 --> A4 --> A5
    A6 --> A7 --> A8 --> A9
    B1 --> B2 --> B3
```

---

## Notes

- All client-side logic (button handling, mic control) is out of scope.
- Focus only on agent/server-side changes.
- Ensure extensibility for future participant types.