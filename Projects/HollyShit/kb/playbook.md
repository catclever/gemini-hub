---
title: HollyShit Operational Playbook
description: 'HollyShit Operational Playbook updated after #087/#088/#089 with Phase
  1 v3 showcase (Gate 1 & 2), Phase 2 v3 Translator32D (CUDA+MLX), and Phase 4 v3
  Holographic 50k verifier (Gate 3) recipes.'
date: '2026-12-06'
---

# HollyShit Operational Playbook

## Verified Operational Procedures & Recipes

### 1. Pre-Flight Verification & Self-Tests
Before committing, training, or pushing, run syntax & offline regression tests (`HF_HUB_OFFLINE=1`):
```bash
# Active regression tests (Git-tracked under tests/)
HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_phase0_v3_god_manifold.py
HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_phase0_v4_hierarchical_god.py
HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_verify_phase0_v4_showcase.py
HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_phase1_v2_dual_head_charencoder.py
HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_phase1_v3_holographic_charencoder.py
HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_verify_phase1_v3_showcase.py
HF_HUB_OFFLINE=1 REQUIRE_MLX_PARITY=1 PYTHONPATH=. .venv/bin/python tests/test_phase2_v3_translator_32d.py
HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_verify_phase4_v3_holographic_50k.py
HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_phase4_5_dual_space_bridge.py
HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_plan_b_broca_left_brain.py
HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_plan_b_wave_flow.py
HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_task_067_unified_sources.py
HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python tests/test_task_070_phase1_v2_colab_ready.py

# Syntax & import compile check (reorganized phase-prefixed layout)
.venv/bin/python -m py_compile \
  model/phase0_adapter_mlx.py model/phase0_adapter_cuda.py \
  model/phase0_god_encoder_mlx.py model/phase0_god_encoder_cuda.py model/phase0_god_encoder_v4_cuda.py \
  model/phase1_charencoder_cuda.py model/phase1_charencoder_mlx.py model/phase1_charencoder_v3_cuda.py \
  model/phase2_translator_cuda.py model/phase2_translator_mlx.py \
  model/phase2_translator_v3_cuda.py model/phase2_translator_v3_mlx.py \
  model/phase4_hippo_oracle.py model/phase4_flow_unet_cuda.py model/phase4_flow_unet_mlx.py \
  model/phase5_bicameral_right_brain.py \
  training/infra/__init__.py training/infra/colab_drive_guard.py training/infra/npz_chunk_router.py \
  training/losses/phase0_god_manifold_loss.py training/losses/phase0_god_manifold_v4_loss.py \
  training/losses/phase1_char_encoder_v2_loss.py training/losses/phase1_char_encoder_v3_loss.py \
  training/losses/phase4_loss_hippo_cfm.py \
  training/train_phase0_v3_cuda.py training/train_phase0_v4_cuda.py \
  training/train_phase1_charencoder_cuda.py training/train_phase1_v3_charencoder_cuda.py \
  training/train_phase2_translator_cuda.py training/train_phase2_v3_translator_cuda.py \
  training/train_phase4_hippo_flow_cuda.py training/train_phase5_mamba_flow_cuda.py training/train_phase5_right_brain_stage1.py \
  evals/verify_phase0_v4_showcase.py evals/verify_phase1_v3_showcase.py evals/verify_phase4_v3_holographic_50k.py
```

### 2. Training & Graduation Verification Pipelines (CUDA & Colab & Local MPS)
- **Phase 0 v4 MUVERA+SONAR Hierarchical GodEncoder Training** (`notebooks/HollyShit_Phase0_v4.ipynb`):
  ```bash
  .venv/bin/python -m training.train_phase0_v4_cuda --sonar_mode online --sonar_batch_size 128 --config_file dataset_config.json --no_prefetch --auto_resume --keep_last_ckpts 3
  ```
- **Phase 0 v4 Local 2,048-Clause Graduation Showcase (`#085`)**:
  ```bash
  HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python evals/verify_phase0_v4_showcase.py \
    --ckpt_dir checkpoints/p0_v4/p0_v4_muvera_sonar_step_48000 \
    --parquet_path data/Basic_ZH/chunked_mixed_omni_prefix20k.parquet \
    --pool_size 2048 --local_files_only
  ```
- **Phase 1 v3 Holographic Dual-Head CharEncoder Distillation (`#086`, `notebooks/HollyShit_Phase1_v3.ipynb`)**:
  ```bash
  .venv/bin/python -m training.train_phase1_v3_charencoder_cuda \
    --teacher_ckpt checkpoints/p0_v4/p0_v4_muvera_sonar_step_48000 \
    --sonar_mode online --sonar_batch_size 128 --config_file dataset_config.json --no_prefetch --auto_resume --keep_last_ckpts 3
  ```
- **Phase 1 v3 Local 2,048-Clause Graduation Showcase — Gate 1 & Gate 2 (`#087`)**:
  ```bash
  HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python evals/verify_phase1_v3_showcase.py \
    --ckpt_dir checkpoints/p1_v3/charencoder_pt_v3_best \
    --compare_ckpt checkpoints/p1_v3/charencoder_pt_v3_step_36000 \
    --teacher_ckpt checkpoints/p0_v4/p0_v4_muvera_sonar_step_48000 \
    --parquet_path data/Basic_ZH/chunked_mixed_omni_prefix20k.parquet \
    --pool_size 2048 --local_files_only
  ```
- **Phase 2 v3 Pure 32-D Vocal-Cord Translator Training (`#088`, CUDA + MLX Safetensors Export)**:
  ```bash
  .venv/bin/python -m training.train_phase2_v3_translator_cuda \
    --encoder_ckpt checkpoints/p1_v3/charencoder_pt_v3_best \
    --data_path data/Basic_ZH/chunked_mixed_omni.parquet \
    --max_seq_len 128 --out_dir checkpoints/p2_v3 --auto_resume
  ```
- **Phase 4 v3 Holographic-Conditioned Left Brain 50k Verification — Gate 3 (`#089`)**:
  ```bash
  .venv/bin/python evals/verify_phase4_v3_holographic_50k.py \
    --p1_ckpt checkpoints/p1_v3/charencoder_pt_v3_best \
    --p0_ckpt checkpoints/p0_v4/p0_v4_muvera_sonar_step_48000 \
    --translator_ckpt checkpoints/p2_v3/translator_32d_best \
    --cond_mode all --steps 10000 --batch_size 128 --out_dir /content/drive/MyDrive/hollyshit/evals/p4_v3_50k
  ```
- **Legacy Phase 4/5 Dual-Space Pipelines**:
  ```bash
  .venv/bin/python training/train_phase4_hippo_flow_cuda.py --cavity_prob 0.35 --ce_weight 0.1
  .venv/bin/python training/train_phase5_right_brain_stage1.py
  ```

### 3. Release & Branch Push Recipe
- **Mainline Release**:
  ```bash
  git add <target_files>
  git commit -m "<type>(<scope>): <description> (#<task_id>)"
  git push origin main
  ```
- **Remote Phase/Milestone Backup Branch** (No local branch needed):
  ```bash
  git push origin HEAD:refs/heads/<backup_branch_name>
  ```
