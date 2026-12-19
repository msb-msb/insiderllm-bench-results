# vet_gguf.py --reference: the example on guides/vet-local-model, run for real (2026-12-18)

Commands exactly as printed on the page, in an empty directory, with gguf 0.19.0 and the published
`tools/vet_gguf.py` (sha256 `25380501b6b0882d91f2e21de0ed722474b85f07f2287a9c50076d3b1be5d147`). Each `curl`
fetched only the first 4 MiB; neither model was downloaded in full or loaded.

```
curl -L -r 0-4194303 -o suspect-head.gguf   https://huggingface.co/vantagewithai/Krea-2-Turbo-GGUF/resolve/main/krea2_turbo-Q4_K_M.gguf
curl -L -r 0-4194303 -o reference-head.gguf https://huggingface.co/byteshape/Krea-2-Turbo-GGUF/resolve/main/Krea-2-Turbo-Q4_K_M-4.93bpw.gguf
python vet_gguf.py --header-only --reference reference-head.gguf suspect-head.gguf
```

Exit code 1 (flagged). Output: `vet-reference-output.txt`; slice hashes: `slices.sha256`.

Sweep the same day: 127 GGUFs in our model store, each against its own tensor list with no reference keys.
10 flagged: 3 chat-template findings the earlier version also raised, 7 for custom metadata keys from
fork or special formats (PrismML `prism.*` x3, NariQ `trellis.*` x2, `lilicorr.*`, LTX-2.5 config/license strings).
