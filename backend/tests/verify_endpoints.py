import httpx
import json

BASE_URL = "http://127.0.0.1:8000/api/v1"

def test_endpoints():
    print("Testing Backend API Endpoints on http://127.0.0.1:8000 ...")
    
    with httpx.Client(base_url=BASE_URL, timeout=10.0) as client:
        # 1. Test Meetings List
        r = client.get("/meetings")
        assert r.status_code == 200, f"List meetings failed: {r.text}"
        meetings = r.json()
        print(f"[PASS] GET /meetings: Received {len(meetings)} seeded meetings.")
        assert len(meetings) > 0
        
        m_id = meetings[0]["id"]
        
        # 2. Test Single Meeting Detail
        r = client.get(f"/meetings/{m_id}")
        assert r.status_code == 200
        m_detail = r.json()
        print(f"[PASS] GET /meetings/{m_id}: Retrieved '{m_detail['title']}' with {len(m_detail['decisions'])} decisions, {len(m_detail['action_items'])} action items.")
        
        # 3. Test Ask The Meeting Chat with Grounded Question
        chat_payload = {"question": "What is due this Friday?"}
        r = client.post(f"/meetings/{m_id}/chat", json=chat_payload)
        assert r.status_code == 200
        chat_resp = r.json()
        print(f"[PASS] POST /meetings/{m_id}/chat (Grounded query):")
        print(f"   Answer: {chat_resp['answer']}")
        print(f"   Evidence Quote: {chat_resp.get('evidence_quote')}")
        print(f"   Confidence: {chat_resp.get('confidence_score')}")
        assert chat_resp["has_evidence"] is True
        
        # 4. Test Ask The Meeting Chat with Hallucinated / Absent Question
        chat_payload_absent = {"question": "What is the launch date for the lunar mission?"}
        r = client.post(f"/meetings/{m_id}/chat", json=chat_payload_absent)
        assert r.status_code == 200
        chat_resp_absent = r.json()
        print(f"[PASS] POST /meetings/{m_id}/chat (Refusal check):")
        print(f"   Answer: {chat_resp_absent['answer']}")
        assert chat_resp_absent["has_evidence"] is False
        assert "not found" in chat_resp_absent["answer"].lower()
        
        # 5. Test Annotations Endpoint
        r = client.get(f"/meetings/{m_id}/annotations")
        assert r.status_code == 200
        annotations = r.json()
        print(f"[PASS] GET /meetings/{m_id}/annotations: {len(annotations)} ground truth labels found.")
        
        # 6. Test Ablation Run Endpoint
        r = client.post(f"/meetings/{m_id}/experiments/run-ablation?ablation_type=ablation_C")
        assert r.status_code == 200
        abl_res = r.json()
        print(f"[PASS] POST /meetings/{m_id}/experiments/run-ablation (Exp C):")
        print(f"   Action F1: {abl_res.get('action_item_f1')}, Cov: {abl_res.get('evidence_coverage_rate')}%, Halluc: {abl_res.get('unsupported_claim_rate')}%")
        
        # 7. Test Export Endpoints
        r_md = client.get(f"/meetings/{m_id}/reports/markdown")
        assert r_md.status_code == 200
        print(f"[PASS] GET /meetings/{m_id}/reports/markdown: Generated {len(r_md.text)} bytes of Markdown report.")
        
        r_tex = client.get(f"/meetings/{m_id}/reports/latex")
        assert r_tex.status_code == 200
        print(f"[PASS] GET /meetings/{m_id}/reports/latex: Generated {len(r_tex.text)} bytes of LaTeX conference paper.")
        
        r_csv = client.get(f"/meetings/{m_id}/reports/csv")
        assert r_csv.status_code == 200
        print(f"[PASS] GET /meetings/{m_id}/reports/csv: Generated {len(r_csv.text)} bytes of experiment telemetry CSV.")

    print("\n[SUCCESS] ALL BACKEND API ENDPOINTS VERIFIED AND PASSING WITH FLYING COLORS!")

if __name__ == "__main__":
    test_endpoints()
