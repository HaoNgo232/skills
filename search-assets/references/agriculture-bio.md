# Biology & Agriculture Field Sourcing Reference

Load this reference when sourcing **any plant, weed, crop, insect, or plant disease** for videos or documentaries. Stock libraries (`Pexels`, `Pixabay`, `Unsplash`) rarely tag exact species or crop-specific habitats, so route species-level visuals through `bio` (`iNaturalist` + `GBIF`, zero API key) first.

## 1. General Workflow (Any Species or Crop)

1. **Resolve the scientific taxon:** Convert the local/common name into its Latin binomial (`--taxon`) and extract the host crop or habitat (`--context`). If the scientific name is uncertain or has synonyms, verify it first with a quick `web` search before calling `bio`.
2. **Query `bio` with habitat context:**
   ```bash
   node ~/.agents/skills/search-assets/scripts/search-bio-assets.mjs \
     --taxon "<Scientific Name>" --context "<crop/habitat>" --preview-dir "./temp/previews" --limit 6
   ```
   `--context` prioritizes iNaturalist observations whose field notes match the habitat, then supplements with general research-grade specimens.
3. **Verify morphology + habitat in previews (`read_file`):** Confirm both that the specimen matches the real species' traits and that it appears in the target environment (e.g., growing in the target crop field rather than on dry concrete or a plain studio background).
4. **Fallback after 2 loops:** If neither `bio` nor `web` yields a photo scoring `>= 8/10`, stop and give the user ready-to-search keywords (local name + scientific binomial + habitat) to supply an authentic photo.

## 2. Illustrative Examples (Pattern Only — Not a Fixed List)

Apply the same pattern to any crop, weed, pest, or pathogen:

- **Weed in crop:** *"cỏ đuôi phụng mọc trong ruộng lúa"* → `--taxon "Leptochloa chinensis" --context "rice"` (look for spreading, slender reddish/green panicles among rice plants).
- **Pest on host:** *"sâu cuốn lá hại lúa"* → `--taxon "Cnaphalocrocis medinalis" --context "rice"` (look for folded rice leaf blades or larvae on paddy foliage).
- **Plant disease:** *"bệnh đạo ôn trên lá lúa"* → `--taxon "Magnaporthe oryzae" --context "rice"` (or `--search '"Magnaporthe oryzae" "rice blast" leaf'` via `web` if `bio` has few macro lesions).
