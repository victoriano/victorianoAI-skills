# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib", "pandas", "wordcloud"]
# ///
"""
WhatsApp Chat Export Analyzer
Parses WhatsApp exports and generates visualizations and reports.
"""

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
import zipfile
import tempfile

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
from wordcloud import WordCloud

# Spanish stopwords for word cloud
STOPWORDS_ES = {
    "de", "la", "que", "el", "en", "y", "a", "los", "del", "se", "las", "por",
    "un", "para", "con", "no", "una", "su", "al", "lo", "como", "más", "pero",
    "sus", "le", "ya", "o", "este", "sí", "porque", "esta", "entre", "cuando",
    "muy", "sin", "sobre", "también", "me", "hasta", "hay", "donde", "quien",
    "desde", "todo", "nos", "durante", "todos", "uno", "les", "ni", "contra",
    "otros", "ese", "eso", "ante", "ellos", "e", "esto", "mí", "antes", "algunos",
    "qué", "unos", "yo", "otro", "otras", "otra", "él", "tanto", "esa", "estos",
    "mucho", "quienes", "nada", "muchos", "cual", "poco", "ella", "estar", "estas",
    "algunas", "algo", "nosotros", "mi", "mis", "tú", "te", "ti", "tu", "tus",
    "ellas", "nosotras", "vosotros", "vosotras", "os", "mío", "mía", "míos", "mías",
    "tuyo", "tuya", "tuyos", "tuyas", "suyo", "suya", "suyos", "suyas", "nuestro",
    "nuestra", "nuestros", "nuestras", "vuestro", "vuestra", "vuestros", "vuestras",
    "esos", "esas", "estoy", "estás", "está", "estamos", "estáis", "están", "esté",
    "estés", "estemos", "estéis", "estén", "estaré", "estarás", "estará", "estaremos",
    "estaréis", "estarán", "estaría", "estarías", "estaríamos", "estaríais", "estarían",
    "estaba", "estabas", "estábamos", "estabais", "estaban", "estuve", "estuviste",
    "estuvo", "estuvimos", "estuvisteis", "estuvieron", "he", "has", "ha", "hemos",
    "habéis", "han", "haya", "hayas", "hayamos", "hayáis", "hayan", "habré", "habrás",
    "habrá", "habremos", "habréis", "habrán", "habría", "habrías", "habríamos",
    "habríais", "habrían", "había", "habías", "habíamos", "habíais", "habían", "hube",
    "hubiste", "hubo", "hubimos", "hubisteis", "hubieron", "ser", "soy", "eres", "es",
    "somos", "sois", "son", "sea", "seas", "seamos", "seáis", "sean", "seré", "serás",
    "será", "seremos", "seréis", "serán", "sería", "serías", "seríamos", "seríais",
    "serían", "era", "eras", "éramos", "erais", "eran", "fui", "fuiste", "fue",
    "fuimos", "fuisteis", "fueron", "tener", "tengo", "tienes", "tiene", "tenemos",
    "tenéis", "tienen", "tenga", "tengas", "tengamos", "tengáis", "tengan", "tendré",
    "tendrás", "tendrá", "tendremos", "tendréis", "tendrán", "tendría", "tendrías",
    "tendríamos", "tendríais", "tendrían", "tenía", "tenías", "teníamos", "teníais",
    "tenían", "tuve", "tuviste", "tuvo", "tuvimos", "tuvisteis", "tuvieron", "hacer",
    "hago", "haces", "hace", "hacemos", "hacéis", "hacen", "haga", "hagas", "hagamos",
    "hagáis", "hagan", "haré", "harás", "hará", "haremos", "haréis", "harán", "haría",
    "harías", "haríamos", "haríais", "harían", "hacía", "hacías", "hacíamos", "hacíais",
    "hacían", "hice", "hiciste", "hizo", "hicimos", "hicisteis", "hicieron", "ir", "voy",
    "vas", "va", "vamos", "vais", "van", "vaya", "vayas", "vayamos", "vayáis", "vayan",
    "iré", "irás", "irá", "iremos", "iréis", "irán", "iría", "irías", "iríamos", "iríais",
    "irían", "iba", "ibas", "íbamos", "ibais", "iban", "poder", "puedo", "puedes",
    "puede", "podemos", "podéis", "pueden", "pueda", "puedas", "podamos", "podáis",
    "puedan", "podré", "podrás", "podrá", "podremos", "podréis", "podrán", "podría",
    "podrías", "podríamos", "podríais", "podrían", "podía", "podías", "podíamos",
    "podíais", "podían", "pude", "pudiste", "pudo", "pudimos", "pudisteis", "pudieron",
    "decir", "digo", "dices", "dice", "decimos", "decís", "dicen", "diga", "digas",
    "digamos", "digáis", "digan", "diré", "dirás", "dirá", "diremos", "diréis", "dirán",
    "diría", "dirías", "diríamos", "diríais", "dirían", "decía", "decías", "decíamos",
    "decíais", "decían", "dije", "dijiste", "dijo", "dijimos", "dijisteis", "dijeron",
    "ver", "veo", "ves", "ve", "vemos", "veis", "ven", "vea", "veas", "veamos", "veáis",
    "vean", "veré", "verás", "verá", "veremos", "veréis", "verán", "vería", "verías",
    "veríamos", "veríais", "verían", "veía", "veías", "veíamos", "veíais", "veían",
    "vi", "viste", "vio", "vimos", "visteis", "vieron", "si", "pues", "así", "bien",
    "luego", "entonces", "ahora", "aquí", "allí", "solo", "siempre", "nunca", "vez",
    "cada", "mismo", "creo", "bueno", "vale", "ok", "gracias", "hola", "buenas",
    "buenos", "días", "día", "imagen", "omitida", "video", "audio", "documento",
    "mensaje", "eliminó", "editó"
}


def parse_whatsapp_export(file_path: str) -> list[dict]:
    """Parse WhatsApp export file and return list of messages."""
    messages = []
    
    # Handle zip files
    if file_path.endswith('.zip'):
        with zipfile.ZipFile(file_path, 'r') as zf:
            # Find the chat file
            chat_files = [f for f in zf.namelist() if f.endswith('.txt') and not f.startswith('__MACOSX')]
            if not chat_files:
                raise ValueError("No .txt file found in zip")
            with zf.open(chat_files[0]) as f:
                content = f.read().decode('utf-8')
    else:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    
    # WhatsApp format: [DD/MM/YY, HH:MM:SS] Name: Message
    # Also handles: [DD/MM/YY HH:MM:SS] Name: Message (without comma)
    pattern = r'\[(\d{1,2}/\d{1,2}/\d{2,4}),?\s*(\d{1,2}:\d{2}(?::\d{2})?)\]\s*([^:]+?):\s*(.*?)(?=\[\d{1,2}/\d{1,2}/\d{2,4}|$)'
    
    # System message pattern (no sender)
    system_pattern = r'\[(\d{1,2}/\d{1,2}/\d{2,4}),?\s*(\d{1,2}:\d{2}(?::\d{2})?)\]\s*([^:\[]+?)(?=\[\d{1,2}/\d{1,2}/\d{2,4}|$)'
    
    for match in re.finditer(pattern, content, re.DOTALL):
        date_str, time_str, sender, message = match.groups()
        
        # Parse date
        try:
            # Try DD/MM/YY format first
            if len(date_str.split('/')[-1]) == 2:
                dt = datetime.strptime(f"{date_str} {time_str}", "%d/%m/%y %H:%M:%S")
            else:
                dt = datetime.strptime(f"{date_str} {time_str}", "%d/%m/%Y %H:%M:%S")
        except ValueError:
            try:
                dt = datetime.strptime(f"{date_str} {time_str}", "%d/%m/%y %H:%M")
            except ValueError:
                continue
        
        sender = sender.strip()
        message = message.strip()
        
        # Skip system messages
        if sender.startswith('‎') or 'cifrados de extremo a extremo' in message:
            continue
            
        # Detect message types
        msg_type = 'text'
        if '‎imagen omitida' in message or 'imagen omitida' in message:
            msg_type = 'image'
        elif '‎Video omitido' in message or 'video omitido' in message.lower():
            msg_type = 'video'
        elif '‎audio omitido' in message or 'audio omitido' in message.lower():
            msg_type = 'audio'
        elif '‎documento omitido' in message or 'documento omitido' in message.lower():
            msg_type = 'document'
        elif '‎Se eliminó este mensaje' in message or 'eliminó este mensaje' in message:
            msg_type = 'deleted'
        elif '‎Tarjeta de contacto omitida' in message:
            msg_type = 'contact'
        
        messages.append({
            'datetime': dt,
            'date': dt.date(),
            'time': dt.time(),
            'hour': dt.hour,
            'weekday': dt.weekday(),
            'sender': sender,
            'message': message,
            'type': msg_type,
            'word_count': len(message.split()) if msg_type == 'text' else 0,
            'char_count': len(message) if msg_type == 'text' else 0
        })
    
    return messages


def generate_stats(messages: list[dict]) -> dict:
    """Generate comprehensive statistics from messages."""
    if not messages:
        return {}
    
    df = pd.DataFrame(messages)
    
    # Basic stats
    total_messages = len(messages)
    total_words = df['word_count'].sum()
    text_messages = df[df['type'] == 'text']
    
    # Detect conversation starters (message after 2+ hours of silence)
    df_sorted = df.sort_values('datetime').reset_index(drop=True)
    conversation_starters = Counter()
    SILENCE_THRESHOLD_HOURS = 2
    
    for i in range(len(df_sorted)):
        if i == 0:
            # First message ever starts a conversation
            conversation_starters[df_sorted.iloc[i]['sender']] += 1
        else:
            time_gap = (df_sorted.iloc[i]['datetime'] - df_sorted.iloc[i-1]['datetime']).total_seconds() / 3600
            if time_gap >= SILENCE_THRESHOLD_HOURS:
                conversation_starters[df_sorted.iloc[i]['sender']] += 1
    
    total_conversations = sum(conversation_starters.values())
    
    # Per-participant stats
    participant_stats = {}
    for sender in df['sender'].unique():
        sender_df = df[df['sender'] == sender]
        sender_text = sender_df[sender_df['type'] == 'text']
        sender_words = sender_text['word_count'].sum()
        conversations_started = conversation_starters.get(sender, 0)
        participant_stats[sender] = {
            'total_messages': len(sender_df),
            'text_messages': len(sender_text),
            'images': len(sender_df[sender_df['type'] == 'image']),
            'videos': len(sender_df[sender_df['type'] == 'video']),
            'audios': len(sender_df[sender_df['type'] == 'audio']),
            'documents': len(sender_df[sender_df['type'] == 'document']),
            'deleted': len(sender_df[sender_df['type'] == 'deleted']),
            'total_words': sender_words,
            'avg_words_per_message': round(sender_text['word_count'].mean(), 1) if len(sender_text) > 0 else 0,
            'percentage': round(len(sender_df) / total_messages * 100, 1),
            'word_percentage': round(sender_words / total_words * 100, 1) if total_words > 0 else 0,
            'conversations_started': conversations_started,
            'conversations_percentage': round(conversations_started / total_conversations * 100, 1) if total_conversations > 0 else 0
        }
    
    # Time-based stats
    messages_by_hour = df.groupby('hour').size().to_dict()
    messages_by_weekday = df.groupby('weekday').size().to_dict()
    
    # Activity over time
    messages_by_date = df.groupby('date').size().to_dict()
    messages_by_date = {str(k): v for k, v in messages_by_date.items()}
    
    # Response patterns (time between messages)
    df_sorted = df.sort_values('datetime')
    response_times = []
    for i in range(1, len(df_sorted)):
        if df_sorted.iloc[i]['sender'] != df_sorted.iloc[i-1]['sender']:
            delta = (df_sorted.iloc[i]['datetime'] - df_sorted.iloc[i-1]['datetime']).total_seconds() / 60
            if delta < 1440:  # Within 24 hours
                response_times.append(delta)
    
    # Word frequency
    all_words = []
    for msg in text_messages['message']:
        words = re.findall(r'\b[a-záéíóúüñ]{3,}\b', msg.lower())
        all_words.extend([w for w in words if w not in STOPWORDS_ES])
    word_freq = Counter(all_words).most_common(50)
    
    # Emoji frequency
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"  # emoticons
        "\U0001F300-\U0001F5FF"  # symbols & pictographs
        "\U0001F680-\U0001F6FF"  # transport & map symbols
        "\U0001F1E0-\U0001F1FF"  # flags
        "\U00002702-\U000027B0"
        "\U000024C2-\U0001F251"
        "]+"
    )
    all_emojis = []
    for msg in df['message']:
        emojis = emoji_pattern.findall(msg)
        all_emojis.extend(emojis)
    emoji_freq = Counter(all_emojis).most_common(20)
    
    # Time span
    first_msg = df['datetime'].min()
    last_msg = df['datetime'].max()
    duration_days = (last_msg - first_msg).days
    
    return {
        'summary': {
            'total_messages': total_messages,
            'text_messages': len(text_messages),
            'total_words': text_messages['word_count'].sum(),
            'total_characters': text_messages['char_count'].sum(),
            'total_images': len(df[df['type'] == 'image']),
            'total_videos': len(df[df['type'] == 'video']),
            'total_audios': len(df[df['type'] == 'audio']),
            'total_documents': len(df[df['type'] == 'document']),
            'deleted_messages': len(df[df['type'] == 'deleted']),
            'participants': len(df['sender'].unique()),
            'first_message': first_msg.isoformat(),
            'last_message': last_msg.isoformat(),
            'duration_days': duration_days,
            'avg_messages_per_day': round(total_messages / max(duration_days, 1), 1),
            'avg_response_time_minutes': round(sum(response_times) / len(response_times), 1) if response_times else 0
        },
        'participants': participant_stats,
        'hourly_activity': messages_by_hour,
        'weekday_activity': messages_by_weekday,
        'daily_activity': messages_by_date,
        'top_words': word_freq,
        'top_emojis': emoji_freq
    }


def plot_messages_by_participant(stats: dict, output_path: str):
    """Bar chart of messages per participant."""
    participants = stats['participants']
    names = list(participants.keys())
    messages = [p['total_messages'] for p in participants.values()]
    
    # Sort by messages
    sorted_data = sorted(zip(names, messages), key=lambda x: x[1], reverse=True)
    names, messages = zip(*sorted_data) if sorted_data else ([], [])
    
    # Truncate names for display
    display_names = [n[:20] + '...' if len(n) > 20 else n for n in names]
    
    fig, ax = plt.subplots(figsize=(12, max(6, len(names) * 0.4)))
    colors = plt.cm.viridis([i/len(names) for i in range(len(names))])
    
    bars = ax.barh(display_names, messages, color=colors)
    ax.set_xlabel('Número de mensajes')
    ax.set_title('Mensajes por participante')
    ax.invert_yaxis()
    
    # Add value labels
    for bar, val in zip(bars, messages):
        ax.text(val + max(messages)*0.01, bar.get_y() + bar.get_height()/2, 
                f'{val}', va='center', fontsize=9)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def plot_words_by_participant(stats: dict, output_path: str):
    """Bar chart of words per participant."""
    participants = stats['participants']
    names = list(participants.keys())
    words = [p['total_words'] for p in participants.values()]
    
    # Sort by words
    sorted_data = sorted(zip(names, words), key=lambda x: x[1], reverse=True)
    names, words = zip(*sorted_data) if sorted_data else ([], [])
    
    # Truncate names for display
    display_names = [n[:20] + '...' if len(n) > 20 else n for n in names]
    
    fig, ax = plt.subplots(figsize=(12, max(6, len(names) * 0.4)))
    colors = plt.cm.plasma([i/len(names) for i in range(len(names))])
    
    bars = ax.barh(display_names, words, color=colors)
    ax.set_xlabel('Número de palabras')
    ax.set_title('Palabras escritas por participante')
    ax.invert_yaxis()
    
    # Add value labels with percentage
    total_words = sum(words)
    for bar, val, name in zip(bars, words, names):
        pct = round(val / total_words * 100, 1) if total_words > 0 else 0
        ax.text(val + max(words)*0.01, bar.get_y() + bar.get_height()/2, 
                f'{val:,} ({pct}%)', va='center', fontsize=9)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def plot_conversations_started(stats: dict, output_path: str):
    """Bar chart of conversations started per participant."""
    participants = stats['participants']
    names = list(participants.keys())
    convos = [p['conversations_started'] for p in participants.values()]
    
    # Sort by conversations
    sorted_data = sorted(zip(names, convos), key=lambda x: x[1], reverse=True)
    names, convos = zip(*sorted_data) if sorted_data else ([], [])
    
    # Filter out zero values
    filtered = [(n, c) for n, c in zip(names, convos) if c > 0]
    if not filtered:
        return
    names, convos = zip(*filtered)
    
    # Truncate names for display
    display_names = [n[:20] + '...' if len(n) > 20 else n for n in names]
    
    fig, ax = plt.subplots(figsize=(12, max(6, len(names) * 0.5)))
    colors = plt.cm.coolwarm([i/len(names) for i in range(len(names))])
    
    bars = ax.barh(display_names, convos, color=colors)
    ax.set_xlabel('Conversaciones iniciadas')
    ax.set_title('¿Quién abre conversaciones? (tras 2h+ de silencio)')
    ax.invert_yaxis()
    
    # Add value labels with percentage
    total_convos = sum(convos)
    for bar, val in zip(bars, convos):
        pct = round(val / total_convos * 100, 1) if total_convos > 0 else 0
        ax.text(val + max(convos)*0.02, bar.get_y() + bar.get_height()/2, 
                f'{val} ({pct}%)', va='center', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def plot_conversations_by_month(messages: list[dict], output_path: str):
    """Grouped bar chart of conversations started per participant by month."""
    SILENCE_THRESHOLD_HOURS = 2
    
    df = pd.DataFrame(messages)
    df_sorted = df.sort_values('datetime').reset_index(drop=True)
    
    # Detect conversation starters with month
    conversation_data = []
    for i in range(len(df_sorted)):
        is_starter = False
        if i == 0:
            is_starter = True
        else:
            time_gap = (df_sorted.iloc[i]['datetime'] - df_sorted.iloc[i-1]['datetime']).total_seconds() / 3600
            if time_gap >= SILENCE_THRESHOLD_HOURS:
                is_starter = True
        
        if is_starter:
            dt = df_sorted.iloc[i]['datetime']
            conversation_data.append({
                'sender': df_sorted.iloc[i]['sender'],
                'month': dt.strftime('%Y-%m')
            })
    
    if not conversation_data:
        return
    
    conv_df = pd.DataFrame(conversation_data)
    
    # Pivot to get counts per sender per month
    pivot = conv_df.groupby(['month', 'sender']).size().unstack(fill_value=0)
    
    # Sort columns by total conversations
    col_totals = pivot.sum().sort_values(ascending=False)
    pivot = pivot[col_totals.index]
    
    # Truncate names
    pivot.columns = [c[:15] + '...' if len(c) > 15 else c for c in pivot.columns]
    
    # Plot grouped bar chart
    fig, ax = plt.subplots(figsize=(14, 6))
    
    x = range(len(pivot.index))
    width = 0.8 / len(pivot.columns)
    colors = plt.cm.tab10.colors[:len(pivot.columns)]
    
    for i, (col, color) in enumerate(zip(pivot.columns, colors)):
        offset = (i - len(pivot.columns)/2 + 0.5) * width
        bars = ax.bar([xi + offset for xi in x], pivot[col], width, label=col, color=color)
    
    ax.set_xlabel('Mes')
    ax.set_ylabel('Conversaciones iniciadas')
    ax.set_title('¿Quién abre conversaciones por mes?')
    ax.set_xticks(x)
    ax.set_xticklabels(pivot.index, rotation=45, ha='right')
    ax.legend(title='Participante', bbox_to_anchor=(1.02, 1), loc='upper left')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def plot_words_by_month(messages: list[dict], output_path: str):
    """Grouped bar chart of words per participant by month."""
    df = pd.DataFrame(messages)
    df['month'] = df['datetime'].apply(lambda x: x.strftime('%Y-%m'))
    
    # Only text messages have words
    text_df = df[df['type'] == 'text']
    
    # Pivot to get word counts per sender per month
    pivot = text_df.groupby(['month', 'sender'])['word_count'].sum().unstack(fill_value=0)
    
    # Sort columns by total words
    col_totals = pivot.sum().sort_values(ascending=False)
    pivot = pivot[col_totals.index]
    
    # Truncate names
    pivot.columns = [c[:15] + '...' if len(c) > 15 else c for c in pivot.columns]
    
    # Plot grouped bar chart
    fig, ax = plt.subplots(figsize=(14, 6))
    
    x = range(len(pivot.index))
    width = 0.8 / len(pivot.columns)
    colors = plt.cm.tab10.colors[:len(pivot.columns)]
    
    for i, (col, color) in enumerate(zip(pivot.columns, colors)):
        offset = (i - len(pivot.columns)/2 + 0.5) * width
        bars = ax.bar([xi + offset for xi in x], pivot[col], width, label=col, color=color)
    
    ax.set_xlabel('Mes')
    ax.set_ylabel('Palabras escritas')
    ax.set_title('Palabras escritas por participante y mes')
    ax.set_xticks(x)
    ax.set_xticklabels(pivot.index, rotation=45, ha='right')
    ax.legend(title='Participante', bbox_to_anchor=(1.02, 1), loc='upper left')
    
    # Format y-axis with thousands separator
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: format(int(x), ',')))
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def plot_hourly_activity(stats: dict, output_path: str):
    """Bar chart of messages by hour of day."""
    hourly = stats['hourly_activity']
    hours = list(range(24))
    counts = [hourly.get(h, 0) for h in hours]
    
    fig, ax = plt.subplots(figsize=(12, 5))
    colors = ['#2E86AB' if 7 <= h <= 22 else '#1A5276' for h in hours]
    
    ax.bar(hours, counts, color=colors, edgecolor='white', linewidth=0.5)
    ax.set_xlabel('Hora del día')
    ax.set_ylabel('Número de mensajes')
    ax.set_title('Actividad por hora del día')
    ax.set_xticks(hours)
    ax.set_xticklabels([f'{h:02d}:00' for h in hours], rotation=45, ha='right')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def plot_weekday_activity(stats: dict, output_path: str):
    """Bar chart of messages by day of week."""
    weekday = stats['weekday_activity']
    days = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
    counts = [weekday.get(i, 0) for i in range(7)]
    
    fig, ax = plt.subplots(figsize=(10, 5))
    colors = ['#2E86AB' if i < 5 else '#E74C3C' for i in range(7)]
    
    ax.bar(days, counts, color=colors, edgecolor='white', linewidth=0.5)
    ax.set_xlabel('Día de la semana')
    ax.set_ylabel('Número de mensajes')
    ax.set_title('Actividad por día de la semana')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def plot_activity_timeline(stats: dict, output_path: str):
    """Line chart of daily message activity over time."""
    daily = stats['daily_activity']
    dates = [datetime.strptime(d, '%Y-%m-%d').date() for d in daily.keys()]
    counts = list(daily.values())
    
    # Create DataFrame for rolling average
    df = pd.DataFrame({'date': dates, 'count': counts}).sort_values('date')
    df['rolling_7d'] = df['count'].rolling(window=7, min_periods=1).mean()
    
    fig, ax = plt.subplots(figsize=(14, 5))
    
    ax.fill_between(df['date'], df['count'], alpha=0.3, color='#2E86AB', label='Diario')
    ax.plot(df['date'], df['rolling_7d'], color='#E74C3C', linewidth=2, label='Media 7 días')
    
    ax.set_xlabel('Fecha')
    ax.set_ylabel('Número de mensajes')
    ax.set_title('Evolución de la actividad del grupo')
    ax.legend()
    
    # Format x-axis
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
    plt.xticks(rotation=45, ha='right')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def plot_wordcloud(stats: dict, output_path: str):
    """Generate word cloud from top words."""
    top_words = dict(stats['top_words'])
    if not top_words:
        return
    
    wc = WordCloud(
        width=1200, height=600,
        background_color='white',
        colormap='viridis',
        max_words=100,
        min_font_size=10
    ).generate_from_frequencies(top_words)
    
    fig, ax = plt.subplots(figsize=(14, 7))
    ax.imshow(wc, interpolation='bilinear')
    ax.axis('off')
    ax.set_title('Palabras más frecuentes', fontsize=16, pad=20)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def plot_participation_pie(stats: dict, output_path: str):
    """Pie chart of participation percentage."""
    participants = stats['participants']
    
    # Sort and get top participants, group others
    sorted_p = sorted(participants.items(), key=lambda x: x[1]['total_messages'], reverse=True)
    
    if len(sorted_p) > 8:
        top_7 = sorted_p[:7]
        others_count = sum(p[1]['total_messages'] for p in sorted_p[7:])
        labels = [p[0][:15] for p in top_7] + ['Otros']
        sizes = [p[1]['total_messages'] for p in top_7] + [others_count]
    else:
        labels = [p[0][:15] for p in sorted_p]
        sizes = [p[1]['total_messages'] for p in sorted_p]
    
    fig, ax = plt.subplots(figsize=(10, 10))
    colors = plt.cm.viridis([i/len(labels) for i in range(len(labels))])
    
    wedges, texts, autotexts = ax.pie(
        sizes, labels=labels, autopct='%1.1f%%',
        colors=colors, startangle=90,
        textprops={'fontsize': 10}
    )
    
    ax.set_title('Distribución de participación')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def plot_message_types(stats: dict, output_path: str):
    """Bar chart of message types."""
    summary = stats['summary']
    
    types = ['Texto', 'Imágenes', 'Videos', 'Audios', 'Documentos', 'Eliminados']
    counts = [
        summary['text_messages'],
        summary['total_images'],
        summary['total_videos'],
        summary['total_audios'],
        summary['total_documents'],
        summary['deleted_messages']
    ]
    
    # Filter out zero values
    filtered = [(t, c) for t, c in zip(types, counts) if c > 0]
    if not filtered:
        return
    types, counts = zip(*filtered)
    
    fig, ax = plt.subplots(figsize=(10, 5))
    colors = ['#2E86AB', '#27AE60', '#E74C3C', '#9B59B6', '#F39C12', '#95A5A6'][:len(types)]
    
    ax.bar(types, counts, color=colors, edgecolor='white', linewidth=0.5)
    ax.set_ylabel('Cantidad')
    ax.set_title('Tipos de mensajes')
    
    # Add value labels
    for i, (t, c) in enumerate(zip(types, counts)):
        ax.text(i, c + max(counts)*0.02, str(c), ha='center', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def generate_report(stats: dict, group_name: str = "WhatsApp") -> str:
    """Generate a markdown report from stats."""
    s = stats['summary']
    
    report = f"""# 📊 Análisis del grupo: {group_name}

## Resumen General

| Métrica | Valor |
|---------|-------|
| 📅 Período | {s['first_message'][:10]} → {s['last_message'][:10]} |
| 📆 Duración | {s['duration_days']} días |
| 💬 Total mensajes | {s['total_messages']:,} |
| 📝 Mensajes de texto | {s['text_messages']:,} |
| 📸 Imágenes | {s['total_images']:,} |
| 🎥 Videos | {s['total_videos']:,} |
| 🎤 Audios | {s['total_audios']:,} |
| 📄 Documentos | {s['total_documents']:,} |
| 🗑️ Eliminados | {s['deleted_messages']:,} |
| 👥 Participantes | {s['participants']} |
| 📊 Media diaria | {s['avg_messages_per_day']} mensajes/día |
| ⏱️ Tiempo respuesta medio | {s['avg_response_time_minutes']:.0f} minutos |

## Participantes

| Nombre | Mensajes | % | Palabras | Media palabras/msg |
|--------|----------|---|----------|-------------------|
"""
    
    # Sort participants by messages
    sorted_p = sorted(stats['participants'].items(), key=lambda x: x[1]['total_messages'], reverse=True)
    for name, p in sorted_p:
        report += f"| {name[:25]} | {p['total_messages']:,} | {p['percentage']}% | {p['total_words']:,} | {p['avg_words_per_message']} |\n"
    
    # Top words
    report += "\n## Palabras más frecuentes\n\n"
    top_words = stats['top_words'][:20]
    report += ", ".join([f"**{w}** ({c})" for w, c in top_words])
    
    # Top emojis
    if stats['top_emojis']:
        report += "\n\n## Emojis más usados\n\n"
        report += " ".join([f"{e} ({c})" for e, c in stats['top_emojis'][:10]])
    
    # Hourly activity
    report += "\n\n## Horas más activas\n\n"
    sorted_hours = sorted(stats['hourly_activity'].items(), key=lambda x: x[1], reverse=True)[:5]
    for h, c in sorted_hours:
        report += f"- **{h:02d}:00 - {(h+1)%24:02d}:00**: {c} mensajes\n"
    
    # Weekday activity
    report += "\n## Días más activos\n\n"
    days = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
    sorted_weekdays = sorted(stats['weekday_activity'].items(), key=lambda x: x[1], reverse=True)
    for d, c in sorted_weekdays[:3]:
        report += f"- **{days[d]}**: {c} mensajes\n"
    
    return report


def main():
    parser = argparse.ArgumentParser(description='Analyze WhatsApp chat exports')
    parser.add_argument('input', help='Path to WhatsApp export (.txt or .zip)')
    parser.add_argument('--output-dir', '-o', default='/tmp/whatsapp_analysis', 
                        help='Output directory for charts and report')
    parser.add_argument('--name', '-n', default='WhatsApp Group',
                        help='Name of the group for the report')
    parser.add_argument('--json', action='store_true',
                        help='Output stats as JSON instead of generating charts')
    parser.add_argument('--report-only', action='store_true',
                        help='Generate only the markdown report, no charts')
    
    args = parser.parse_args()
    
    # Parse messages
    print(f"📱 Parsing WhatsApp export: {args.input}", file=sys.stderr)
    messages = parse_whatsapp_export(args.input)
    print(f"✅ Found {len(messages)} messages", file=sys.stderr)
    
    if not messages:
        print("❌ No messages found!", file=sys.stderr)
        sys.exit(1)
    
    # Generate stats
    print("📊 Generating statistics...", file=sys.stderr)
    stats = generate_stats(messages)
    
    if args.json:
        print(json.dumps(stats, indent=2, default=str))
        return
    
    # Create output directory
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate report
    report = generate_report(stats, args.name)
    report_path = output_dir / 'report.md'
    report_path.write_text(report)
    print(f"📝 Report saved: {report_path}", file=sys.stderr)
    
    if args.report_only:
        print(report)
        return
    
    # Generate charts
    print("🎨 Generating charts...", file=sys.stderr)
    
    plot_messages_by_participant(stats, output_dir / 'participants.png')
    print(f"  ✓ {output_dir / 'participants.png'}", file=sys.stderr)
    
    plot_words_by_participant(stats, output_dir / 'words.png')
    print(f"  ✓ {output_dir / 'words.png'}", file=sys.stderr)
    
    plot_conversations_started(stats, output_dir / 'conversations.png')
    print(f"  ✓ {output_dir / 'conversations.png'}", file=sys.stderr)
    
    plot_conversations_by_month(messages, output_dir / 'conversations_monthly.png')
    print(f"  ✓ {output_dir / 'conversations_monthly.png'}", file=sys.stderr)
    
    plot_words_by_month(messages, output_dir / 'words_monthly.png')
    print(f"  ✓ {output_dir / 'words_monthly.png'}", file=sys.stderr)
    
    plot_hourly_activity(stats, output_dir / 'hourly.png')
    print(f"  ✓ {output_dir / 'hourly.png'}", file=sys.stderr)
    
    plot_weekday_activity(stats, output_dir / 'weekday.png')
    print(f"  ✓ {output_dir / 'weekday.png'}", file=sys.stderr)
    
    plot_activity_timeline(stats, output_dir / 'timeline.png')
    print(f"  ✓ {output_dir / 'timeline.png'}", file=sys.stderr)
    
    plot_wordcloud(stats, output_dir / 'wordcloud.png')
    print(f"  ✓ {output_dir / 'wordcloud.png'}", file=sys.stderr)
    
    plot_participation_pie(stats, output_dir / 'participation.png')
    print(f"  ✓ {output_dir / 'participation.png'}", file=sys.stderr)
    
    plot_message_types(stats, output_dir / 'types.png')
    print(f"  ✓ {output_dir / 'types.png'}", file=sys.stderr)
    
    print(f"\n✨ Analysis complete! Output in: {output_dir}", file=sys.stderr)
    print(f"\nCharts generated:", file=sys.stderr)
    for f in output_dir.glob('*.png'):
        print(f"  - {f}", file=sys.stderr)


if __name__ == '__main__':
    main()
