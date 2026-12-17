cd /mnt/models/coding-2026-12; R="python3 harness/run_agents.py"
w(){ until grep -q "^OK .*$1" dl.log; do grep -q "^DONE" dl.log && { echo "missing $1"; return 1; }; sleep 20; done; }
echo "RUNNING $(date -Is)" > run/STATUS
$R qwen4-35b-a3b opencode,claude,codex,qwen,pi,aider 2
$R ornith-1.5-9b opencode 2
$R bonsai-2.5-27b opencode 2
$R qwen3.8-27b opencode 2
w MiniCPM5 && $R minicpm5-15b opencode 2
w gpt-oss-20b && $R gpt-oss-20b opencode 2
$R qwen3.8-27b-iq3xxs opencode 2
w Ornith-1.5-35B && $R ornith-1.5-35b opencode 2
$R qwen3.6-35b-a3b opencode 2
echo "DONE $(date -Is)" > run/STATUS
