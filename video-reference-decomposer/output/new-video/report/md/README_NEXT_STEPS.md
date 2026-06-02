# Next steps

1. Inspect `analysis/contact-sheets/frame-contact-sheet.jpg` and `analysis/csv/frame-index.csv`.
2. Review transcript/SRT/audio in `analysis/asr` if available.
3. Copy `json/analysis_template.json` to `json/analysis.json` and replace draft content with the final adaptive decomposition.
4. Validate:

```bash
python C:/Users/Administrator/Desktop/video-reference-decomposer/scripts/validate_analysis.py --project C:/Users/Administrator/Desktop/video-reference-decomposer/output/new-video --analysis-json C:/Users/Administrator/Desktop/video-reference-decomposer/output/new-video/json/analysis.json
```

5. Cut shot clips:

```bash
python C:/Users/Administrator/Desktop/video-reference-decomposer/scripts/split_video.py --video C:/Users/Administrator/Desktop/video-reference-decomposer/output/new-video/00-input/new-video.mp4 --analysis-json C:/Users/Administrator/Desktop/video-reference-decomposer/output/new-video/json/analysis.json --out C:/Users/Administrator/Desktop/video-reference-decomposer/output/new-video/analysis/shots-frames
```

6. Render:

```bash
python C:/Users/Administrator/Desktop/video-reference-decomposer/scripts/render_case.py --project C:/Users/Administrator/Desktop/video-reference-decomposer/output/new-video --analysis-json C:/Users/Administrator/Desktop/video-reference-decomposer/output/new-video/json/analysis.json
```

Fast skeleton option:

```bash
python C:/Users/Administrator/Desktop/video-reference-decomposer/scripts/draft_analysis.py --project C:/Users/Administrator/Desktop/video-reference-decomposer/output/new-video --out C:/Users/Administrator/Desktop/video-reference-decomposer/output/new-video/json/analysis_draft_auto.json --language zh
```
