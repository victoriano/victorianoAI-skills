---
name: whatsapp-analysis
description: Analyze WhatsApp group chat exports (.txt or .zip). Generate statistics, visualizations (bar charts, timelines, word clouds, pie charts), and reports about group dynamics, participation, activity patterns, and message content. Triggers on "whatsapp", "analiza chat", "grupo whatsapp", "export whatsapp", "dinámica grupo", "estadísticas chat".
---

# WhatsApp Chat Analyzer

Analyze WhatsApp exports to understand group dynamics, participation patterns, and content trends.

## ⚠️ Preferencias de Victoriano

1. **SIEMPRE reportar participación por PALABRAS TOTALES, no por número de mensajes.** El número de mensajes es engañoso porque algunos escriben muchos mensajes cortos y otros pocos mensajes largos. Las palabras totales reflejan mejor la contribución real.

2. **"Quién abre conversaciones por mes" → TEXTO, no gráfico.** El chart `conversations_monthly.png` es difícil de leer. En su lugar, escribir un resumen en párrafos con:
   - Número total de conversaciones abiertas ese mes
   - Top 2-3 iniciadores con sus conteos
   - Contexto/interpretación si es relevante (ej: "organizando el evento", "post-vacaciones")
   
   Ejemplo:
   ```
   **Mayo 2025**: 64 convos, el mes más activo. Eduardo (9), Pedro (7), Pablo (6)
   **Junio-Julio**: Baja actividad post-evento. Eduardo y Javi mantienen el grupo vivo
   ```

## Capabilities

- **Participation stats**: Messages per person, percentage, words per message
- **Activity patterns**: By hour of day, day of week, over time
- **Content analysis**: Top words, emojis, message types (text/images/videos/audios)
- **Response patterns**: Average response times
- **Visualizations**: Bar charts, pie charts, timelines, word clouds

## Usage

```bash
# Full analysis with all charts
uv run skills/whatsapp-analysis/scripts/whatsapp_analyzer.py /path/to/chat.txt -o /tmp/wa_analysis -n "Grupo Reforma"

# From zip file
uv run skills/whatsapp-analysis/scripts/whatsapp_analyzer.py /path/to/chat.zip -o /tmp/wa_analysis -n "Mi Grupo"

# JSON stats only (no charts)
uv run skills/whatsapp-analysis/scripts/whatsapp_analyzer.py /path/to/chat.txt --json

# Markdown report only (no charts)
uv run skills/whatsapp-analysis/scripts/whatsapp_analyzer.py /path/to/chat.txt --report-only
```

## Output Files

In the output directory:
- `report.md` - Full markdown report with tables and stats
- `participants.png` - Bar chart of messages per participant
- `words.png` - Bar chart of total words per participant
- `conversations.png` - Bar chart of conversations started per participant
- `conversations_monthly.png` - **Grouped bar chart: who starts conversations by month**
- `words_monthly.png` - **Grouped bar chart: words written by month per participant**
- `hourly.png` - Activity by hour of day
- `weekday.png` - Activity by day of week
- `timeline.png` - Message volume over time with 7-day rolling average
- `wordcloud.png` - Most frequent words visualization
- `participation.png` - Pie chart of participation distribution
- `types.png` - Breakdown by message type

## Recommended Charts

For understanding group dynamics, these are the most insightful:
1. **conversations_monthly.png** - Shows who drives the group over time
2. **words_monthly.png** - Volume of contribution by month
3. **timeline.png** - Overall activity trends
4. **wordcloud.png** - What the group talks about

## WhatsApp Export Format

The script parses the standard WhatsApp export format:
```
[DD/MM/YY, HH:MM:SS] Sender Name: Message text
```

Handles:
- Multi-line messages
- Media placeholders (imagen omitida, video omitido, etc.)
- Deleted messages
- System messages (filtered out)
- Both .txt files and .zip exports

## Workflow

1. User provides WhatsApp export file (.txt or .zip)
2. Run analyzer script with appropriate options
3. Review generated report and charts
4. Send relevant visualizations via Telegram using `message` tool

## Tips

- For groups >6 months, the timeline chart is most insightful
- Word cloud filters Spanish stopwords automatically
- Participation pie chart groups small contributors as "Otros" if >8 participants
- Use `--json` for programmatic access to raw stats
