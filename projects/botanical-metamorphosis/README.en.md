# Botanical Metamorphosis

> 🌐 Language: **English** | [中文](README.md)

> Back to [project index](../README.en.md) ｜ Skills in [../../.agents/skills/](../../.agents/skills/README.md)

---

## 1. Background

- **Project**: botanical-metamorphosis
- **Goal**: fashion-show poster grade human–plant fusion visuals: plants are not "clothing" but body tissue growing from the skin; hair is transformed into plants; poses imitate animals instead of stiff standing; multi-angle, multi-ethnic.
- **Type**: image
- **Channel**: vertical posters for social media (1024×1536 / 1536×2304, 2:3)
- **Delivery date**: 2026-12-18

---

## 2. Deliverables

| # | Purpose | Size | Ratio | Count |
|---|---------|------|-------|-------|
| 1 | 5 batches of candidate posters (round 1) | 1024×1536 | 2:3 | 5 batches × 10 = 50 |
| 2 | 3 batches (round 2, high resolution) | 1536×2304 | 2:3 | 3 batches × 10 = 30 |
| 3 | 5 batches (round 3, East Asian women 18–30) | 1536×2304 | 2:3 | 5 batches × 10 = 50 |
| Total | 13 batches of candidate posters | — | 2:3 | 13 batches × 10 = 130 |

> Generated files are **not committed**: everything lives in `work/botanical-metamorphosis/batch-01..13/` (`work/` is git-ignored). Each image has its `.api.json` and `requests.jsonl` record.

---

## 3. Skills / Methods

| # | Skill or method | Link | Input |
|---|-----------------|------|-------|
| 1 | Text-to-image (Z-Image-Turbo) | [text-to-image-comfyui](../../.agents/skills/text-to-image-comfyui/SKILL.md) | prompt + fixed seed |

---

## 4. Plan (13 batches × 10)

| Batch | Sub-theme | Focus | Seeds |
|-------|-----------|-------|-------|
| batch-01 | Sprout · Planted Body | plants grow out of skin, full coverage; hair begins to turn into plants | 3001–3010 |
| batch-02 | Flower Crown · Vine Hair | hair fully transformed into flower vines / crowns | 3101–3110 |
| batch-03 | Beast Motion · Instinct | animal postures (stalking, rearing cobra, perched heron, crouched deer) | 3201–3210 |
| batch-04 | Four Seasons · Flower Realms | seasonal plants and environments | 3301–3310 |
| batch-05 | Ascension · Motion | leaps, spins, wing spread and dramatic camera angles | 3401–3410 |
| batch-06 | Spread Wings · Takeoff | high resolution (1536×2304); eagles, cranes, swans, peacocks, falcons taking off | 4001–4010 |
| batch-07 | Pounce · Predator | big leaping poses: snow leopard, tiger, jaguar, deer | 4101–4110 |
| batch-08 | Rear Up · Rivalry | cobra rise, rearing horse, stag, mantis strike, standing tiger | 4201–4210 |
| batch-09 | Bionic · Cat | East Asian women 18–30; one animal per batch — classic cat actions: loafing, stretching, grooming, arching, pouncing, sitting, curled sleep, pawing, slinking, looking back | 9601–9610 |
| batch-10 | Bionic · Bird | all bird: perched, taking off, soaring, banking, preening, hopping, pecking, one-leg stand, wing stretch, head turn | 9701–9710 |
| batch-11 | Bionic · Snake | all snake: coil, hood rise, S-walk, strike, branch wrap, basking, peeking, tongue sniff, upright S, swimming | 9801–9810 |
| batch-12 | Bionic · Fox | all fox: curled sleep, snow pounce, alert sit, stalking, leap, look back, peeking, stretch, light steps, yawn | 9901–9910 |
| batch-13 | Bionic · Deer | all deer: alert stand, grazing, lying in grass, leap, look back, light steps, reaching leaves, hiding, running, curious head tilt | 10001–10010 |

Per-image tables for batch-01..05 (model / plants / pose / camera) are kept in the Chinese version of this file. Batches 06–13 are covered by the plan table above and the local generation records under `work/botanical-metamorphosis/` (not committed).

---

## 5. Prompt & Parameters

Shared template (Z-Image-Turbo, no negative prompt):

```text
hyperrealistic fashion editorial photograph, adult <ethnicity> female model,
her entire body is enclosed in densely layered living <plants> from neck to ankles,
forming a seamless botanical skin with no visible fabric, no seams, no straps,
modest, fully covered, no exposed skin except face hands and feet,
her hair has transformed into <plant hair>, <animal pose>, <camera>,
<scene>, <light>, natural skin texture, realistic anatomy, extreme detail, <lens>mm lens, no text
```

Example for batch-01 (round 1):

```bash
cd .agents/skills/text-to-image-comfyui
python3 scripts/comfyui_gen.py --check
python3 scripts/comfyui_gen.py \
  --prompt "<template>" --width 1024 --height 1536 --steps 12 --seed <seed> \
  --filename-prefix bm-b01-01 --out-dir ../../work/botanical-metamorphosis/batch-01
```

- Parameters: 1024×1536 for round 1, 1536×2304 for rounds 2–3; steps=12; Z-Image-Turbo; fixed seeds
- Reproducibility: model + prompt text + parameters + seed (`.api.json` and `requests.jsonl` are written automatically)

---

## 6. Run record

| Batch | Status | Output dir (not committed) |
|-------|--------|----------------------------|
| batch-01 | ✅ 10/10 success | `work/botanical-metamorphosis/batch-01/` |
| batch-02 | ✅ 10/10 success | `work/botanical-metamorphosis/batch-02/` |
| batch-03 | ✅ 10/10 success | `work/botanical-metamorphosis/batch-03/` |
| batch-04 | ✅ 10/10 success | `work/botanical-metamorphosis/batch-04/` |
| batch-05 | ✅ 10/10 success | `work/botanical-metamorphosis/batch-05/` |
| batch-06 | ✅ 10/10 success (1536×2304) | `work/botanical-metamorphosis/batch-06/` |
| batch-07 | ✅ 10/10 success (1536×2304) | `work/botanical-metamorphosis/batch-07/` |
| batch-08 | ✅ 10/10 success (1536×2304) | `work/botanical-metamorphosis/batch-08/` |
| batch-09 | ✅ 10/10 success (1536×2304, East Asian 18–30, one animal: cat) | `work/botanical-metamorphosis/batch-09/` |
| batch-10 | ✅ 10/10 success (1536×2304, East Asian 18–30, one animal: bird) | `work/botanical-metamorphosis/batch-10/` |
| batch-11 | ✅ 10/10 success (1536×2304, East Asian 18–30, one animal: snake) | `work/botanical-metamorphosis/batch-11/` |
| batch-12 | ✅ 10/10 success (1536×2304, East Asian 18–30, one animal: fox) | `work/botanical-metamorphosis/batch-12/` |
| batch-13 | ✅ 10/10 success (1536×2304, East Asian 18–30, one animal: deer) | `work/botanical-metamorphosis/batch-13/` |

> Earlier trial runs were discarded: the first wording ("no fabric") produced insufficient coverage, so the whole set was regenerated with a "plant skin from neck to ankles" template; the final delivery is the third generation (`_00003_`).

### Known trade-offs

- No African models (per user request); from batch-09 onward the cast is fixed to East Asian women aged 18–30.
- High-resolution batches are 1536×2304 (steps=12, about 100 s per image).
- From batch-09 onward the template is a "living botanical garment replacing clothes": chest, waist and hips covered by living petals and leaves with no fabric or seams, while shoulders, arms and legs are natural skin with a few plant accents; body type is natural healthy graceful proportions.
- From batch-09 onward each batch imitates exactly one animal (cat / bird / snake / fox / deer) across 10 classic actions, with varied camera angles including top-down, low angle, profile, over-shoulder and close-ups.
- Poses are written as joint-and-contact geometry: palms flat on the ground, both knees down, elbows locked, chest lowered, hips raised high, on tiptoes, back against a trunk — not just similes like "like a cat stretching", which the model degrades into ordinary fashion standing poses.
- Known weak spot: airborne / high-speed actions (take-off, leap, running) still drift toward dance poses on Z-Image-Turbo; grounded, weight-bearing and curled actions (stretch, curled sleep, perching, crouching, coiling, stalking, cowering) reproduce best.
- Camera angles across batches: front / 3/4 / profile / back / low angle / top-down / high angle / close-up / wide / over-shoulder / dutch angle.
- The multi-angle LoRA "one image → 8 angles" route was not used; each image has its own independent camera angle.

---

## 7. Checklist

- [x] Server `--check` passed, models present
- [x] 13 batches × 10 = 130 images, all `status: success`
- [x] `.api.json` + `requests.jsonl` records for every image
- [x] Outputs are under `work/`, not committed
- [ ] Pick final batches (pending user review)
