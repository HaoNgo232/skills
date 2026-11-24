# VieNeu-TTS Voice Catalog & Selection Guide

This guide assists AI agents and developers in selecting the optimal voice profile for Vietnamese audio generation tasks.

---

## 1. Quick Voice Recommendation Matrix

| Use Case / Scenario | Accent | Gender | Recommended Voice | Rationale |
|---|---|---|---|---|
| **News, tech reviews, corporate reports, announcements** | Northern | Female | `Mai Anh` | Crisp broadcast anchor voice, highly articulated, authoritative. |
| **Financial news, Southern-targeted business updates** | Southern | Female | `Thùy Dung` | Professional Southern broadcast tone, clear and decisive. |
| **Documentaries, formal male commentary** | Northern | Male | `Minh Đức` | Stately, solid Northern male voice for journalism and documentaries. |
| **Southern formal news narration** | Southern | Male | `Minh Triết` | Deep, articulate Southern male voice with professional pacing. |
| **Conversational AI assistant, chatbot (Default)** | Northern | Male | `Hải Đăng` | Default system voice. Warm, natural, and exceptionally well-balanced. |
| **Friendly female conversational assistant** | Northern | Female | `Trúc Ly` / `Đoan Trang` | Lively, natural Northern female tone with expressive pacing. |
| **Modern Southern casual conversation** | Southern | Male | `Adam` | Natural Southern male voice, youthful and relaxed. |
| **Audiobooks, literature, late-night podcasts** | Southern | Female | `Mỹ Duyên` | Warm, deeply expressive Southern storytelling voice. |
| **Horror stories, mystery, thriller narrations** | Northern | Male | `Thiện Minh` | Deep, deliberate pacing with dramatic tension and suspense. |
| **Southern narrative and novel reading** | Southern | Male | `Đức Trí` / `Thái Sơn` | Gentle, soulful Southern male voice suited for long-form literature. |
| **Northern audiobook and poetry narration** | Northern | Female | `Quỳnh Anh` / `Ngọc Linh` | Melodic, soothing female voice comfortable for extended listening sessions. |
| **Central Vietnam cultural or travel content** | Central | Male / Female | `Quang Sơn` / `Ngọc Trân` | Authentic Central Vietnamese intonation with rich cultural cadence. |

---

## 2. Complete List of 25 Built-In Voices

### Northern Accent (15 Voices)
| Voice ID | Gender | Style | Featured Rank | Description |
|---|---|---|---|---|
| `Hải Đăng` | Male | Natural | 5 | Default system voice. Smooth, warm, highly natural. |
| `Mai Anh` | Female | News | 4 | Broadcast standard, sharp articulation, ideal for news/promos. |
| `Trúc Ly` | Female | Natural | 2 | Youthful, conversational, excellent cheerful expression. |
| `Thiện Minh` | Male | Storytelling | 3 | Deep, slow-paced, suspenseful (ideal for horror/mystery). |
| `Thiền Tâm Đức` | Male | Storytelling | 7 | Calm, serene, suited for meditation and philosophy. |
| `Ngọc Huyền` | Female | Natural | 8 | Everyday relatable female voice. |
| `Minh Đức` | Male | News | - | Robust, authoritative tone for reports and documentaries. |
| `Quỳnh Anh` | Female | Storytelling | - | Gentle and sweet, ideal for audiobooks and poetry. |
| `Ngọc Linh` | Female | Storytelling | - | Soft, engaging narrative guide. |
| `Đoan Trang` | Female | Natural | - | Elegant and airy conversational delivery. |
| `Thanh Bình` | Male | Storytelling | - | Warm baritone storytelling voice. |
| `Phạm Tuyên` | Male | Natural | - | Mature, dependable middle-aged male tone. |
| `Xuân Vĩnh` | Male | Natural | - | Energetic young adult conversational tone. |
| `Quốc Tuấn` | Male | Natural | - | Grounded everyday communicative delivery. |
| `Adam bựa` | Male | Natural | 1 | Casual male tone with witty, humorous undertones. |

### Southern Accent (8 Voices)
| Voice ID | Gender | Style | Featured Rank | Description |
|---|---|---|---|---|
| `Thùy Dung` | Female | News | 6 | Polished Southern female broadcast tone, crisp and direct. |
| `Minh Triết` | Male | News | - | Professional Southern male presenter style. |
| `Mỹ Duyên` | Female | Storytelling | - | Melodic Southern female narrative voice, evocative and warm. |
| `Đức Trí` | Male | Storytelling | - | Gentle, comforting Southern male voice for audiobooks. |
| `Thái Sơn` | Male | Storytelling | - | Resonant Southern folk narrative tone. |
| `Thục Đoan` | Female | Storytelling | - | Serene narrative delivery with distinct Southern warmth. |
| `Kim Thanh` | Female | Storytelling | - | Classic storytelling voice for fairy tales and essays. |
| `Adam` | Male | Natural | - | Modern, upbeat, and natural Southern male voice. |

### Central Accent (2 Voices)
| Voice ID | Gender | Style | Featured Rank | Description |
|---|---|---|---|---|
| `Quang Sơn` | Male | Natural | 9 | Authentic Central Vietnamese male intonation, grounded and genuine. |
| `Ngọc Trân` | Female | Natural | 10 | Graceful Central Vietnamese female cadence, melodic and expressive. |

---

## 3. Dynamic Voice Lookup via CLI

Agents can inspect the live voice registry at any time:

```bash
python ~/.agents/skills/vieneu-tts/scripts/manage.py voices
```

Or via direct HTTP query:
```bash
curl -s http://localhost:8000/v1/voices | jq '.data[] | {name: .name, gender: .gender, description: .description}'
```
