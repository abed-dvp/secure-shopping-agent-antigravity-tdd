# STRIDE Threat Model Assessment: Shopping Assistant Agent

This document outlines the systematic threat modeling assessment for the `shopping-assistant` agent project.

## 1. System Boundaries & Data Flow

```mermaid
graph TD
    User([Customer / Client]) -->|Chat Input| API[FastAPI App / agent_runtime_app.py]
    API -->|Prompt & History| Agent[Shopping Assistant Agent]
    Agent -->|Calls Tool| Tool[redeem_discount_code Tool]
    Tool -->|Read/Write| DB[(In-Memory Stores: DISCOUNT_CODES, REGISTERED_USERS)]
    Agent -->|Inference Request| Gemini[Gemini LLM / Vertex AI]
```

- **Entry Points**:
  - Chat interface exposed via FastAPI runtime (`app/agent_runtime_app.py`).
  - Python tool signature for `redeem_discount_code(user_id, code)`.
- **Data Storage**:
  - In-memory global structures in `app/agent.py` (`DISCOUNT_CODES`, `REGISTERED_USERS`).
- **External Connections**:
  - Connection to Gemini LLM (Vertex AI or Gemini API endpoint).

---

## 2. STRIDE Assessment

### 1. Spoofing (Caller Identity)
- **Threat**: A customer can claim to have a registered user ID (e.g. `buyer_bob` or `shopper_alice`) that is not theirs. Because the agent relies on the user self-reporting their ID during the conversation, any user can spoof any ID to redeem a discount.
- **Severity**: **High**
- **Mitigation**: Authenticate the client at the API boundary (e.g., via OAuth2 or Session tokens) and inject the verified user context directly into the agent execution state, rather than allowing the model to ask and pass a raw string.

### 2. Tampering (Data Manipulation)
- **Threat**: The discount code state is stored in a mutable global Python dictionary. There are no synchronization locks (e.g., asyncio locks), which could lead to race conditions. If two requests attempt to redeem the same code at the exact same millisecond, they could bypass the `used_by` check and double-spend the code.
- **Severity**: **Medium**
- **Mitigation**: Transition from an in-memory dictionary to a transaction-supporting database (e.g., Firestore or Cloud SQL) using atomic transactions to update code state.

### 3. Repudiation (Audit Logging)
- **Threat**: Since the state is entirely in-memory, all redemption logs and usage details disappear if the application container restarts. A user could claim a discount was never used, and there would be no immutable audit trail to prove otherwise.
- **Severity**: **Medium**
- **Mitigation**: Write structured audit records to Cloud Logging or an external database audit table whenever a discount is successfully redeemed.

### 4. Information Disclosure (Sensitive Data Leakage)
- **Threat**: The Gemini model is initialized with a simulated hardcoded API key (`api_key="AIzaSyD-mock-key-value-12345"`). Hardcoding keys exposes the project to secret leaks if a production key is committed. Additionally, raw tool output errors are returned directly to the agent (and potentially to the user).
- **Severity**: **High**
- **Mitigation**: Retrieve API keys via environment variables or GCP Secret Manager. Ensure any tool exception details are sanitized before being returned to the user interface.

### 5. Denial of Service (Resource Exhaustion)
- **Threat**: No rate limits are applied to the FastAPI chat endpoints. A user could spam requests, causing a DoS by exhausting the Vertex AI API quotas and incurring massive costs.
- **Severity**: **Medium**
- **Mitigation**: Configure rate-limiting middleware on the FastAPI application or API gateway (e.g., Cloud Armor or Apigee).

### 6. Elevation of Privilege (Access Control)
- **Threat**: The FastAPI server exposes the agent playground and runtime publicly without authorization checks. An unauthenticated external user can call the agent, execute the `redeem_discount_code` tool, and query backend systems.
- **Severity**: **High**
- **Mitigation**: Secure FastAPI routes with authentication (e.g., Firebase Authentication, GCP IAP, or custom bearer tokens).
