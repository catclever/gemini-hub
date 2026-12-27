# Knowledge Base Index

- [Rameau Architecture & PVE-Native Topology](architecture_and_topology.md): Rameau PVE-Native topology, GitHub public repo, #722F37 burgundy theme, FastAPI + uv + SQLite zero-Redis worker backend architecture.
- [PVE Audio Stack & Chordino Setup Recipe](pve_audio_stack_and_chordino.md): Verified PVE Python 3.11 + ffmpeg + uv extra-build-dependencies recipe for vamp==1.1.0 and chord-extractor (Chordino) on 4GB LXC.
- [PVE CT 107 Music Services (LX / QQ / NetEase)](pve_ct107_music_services.md): PVE CT 107 (172.16.51.7) internal music API stack endpoints (lxmusic-api:9510, qqmusic-api:9502, netease-api:9501) and operational caveats.
- [CREPE ONNX Pitch Tracking & PVE LXC Threading Gotcha](crepe_onnx_pve_setup.md): Verified 1.9 MiB crepe-tiny.onnx tensor signature, onnxruntime setup, and PVE LXC intra_op_num_threads fix.
- [MDX-Net ONNX Vocal Separation (Kim_Vocal_2) on PVE](mdx_vocal_sep_pve_setup.md): Verified 64 MiB Kim_Vocal_2.onnx STFT/ISTFT contract, edge-trimmed chunking, and 4.94s/chunk CPU speed on PVE 4GB LXC.
- [Rameau PVE Build, Runtime & Pipeline Playbook](playbook.md): Reusable PVE build, test, single-port FastAPI+SPA hosting, worker launch commands, and pipeline asset conventions for Rameau.
- [Runtime Memory Benchmark & ONNX Arena Optimization](runtime_memory_benchmark_and_ort_arena.md): Measured RSS/peak memory for rameau-api, Chordino, Kim_Vocal_2.onnx, and CREPE; disabling ONNX CPU mem arena drops Kim_Vocal_2 peak from 2.6 GiB to 1.28 GiB and post-run RSS from 2.46 GiB to 98 MiB.
- [CT 107 Docker Compose Deployment & Update Flow](ct107_docker_deployment.md): Always-on Docker Compose deployment on CT 107 (/opt/stacks/rameau/, port 9517), measured idle RAM (~90 MiB total), update command, and env-manager tunnel on localhost:5217.
- [Basic Pitch ONNX Polyphonic Transcription on PVE](basic_pitch_onnx_pve_setup.md): Verified 226 KB Spotify basic_pitch_nmp.onnx tensor signature (output name mapping :2=onset, :1=note, :0=contour), 22050 Hz overlap windowing, and ORT memory options on PVE.
- [Vocal Quantizer Acoustic Caveats & Pending Refinements](vocal_quantizer_acoustic_caveats.md): Empirical acoustic caveats in quantizer.py: silence-floor noise welding in 3rd-harmonic folding, upward portamento scoop fragmentation, and verified scale-snap/vibrato calibrations.
