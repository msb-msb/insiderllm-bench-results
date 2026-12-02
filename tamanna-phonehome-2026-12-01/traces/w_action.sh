P=8091
for i in $(seq 1 120); do curl -s -o /dev/null http://127.0.0.1:$P/health && break; sleep 2; done
echo "ready after ~$((i*2+20)) s"
TOK=$(curl -s http://127.0.0.1:$P/api/v1/auths/signup -H 'Content-Type: application/json' \
  -d '{"name":"test","email":"test@example.invalid","password":"phonehome-test-2026"}' | python3 -c 'import json,sys;print(json.load(sys.stdin).get("token",""))')
echo "token: ${TOK:+obtained}"
echo "version/updates: $(curl -s http://127.0.0.1:$P/api/version/updates -H "Authorization: Bearer $TOK")"
curl -s -o /dev/null -w "frontend /: %{http_code}\n" http://127.0.0.1:$P/
