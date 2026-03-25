import os # ДОБАВЛЕНО для работы на сервере
from flask import Flask, request, render_template_string
import math

app = Flask(__name__)

# --- РАСШИРЕННАЯ БАЗА ЖЕЛЕЗА ---
HARDWARE = {
    'gpus': {
        # Ультра-Энтузиасты
        'RTX 4090': 100, 'RTX 4080 Super': 92, 'RX 7900 XTX': 90, 'RTX 4080': 88, 
        'RTX 4070 Ti Super': 85, 'RTX 3090 Ti': 84, 'RTX 3090': 82, 'RX 7900 XT': 80,
        # High-End
        'RTX 4070 Super': 78, 'RTX 3080 Ti': 77, 'RX 6900 XT': 76, 'RTX 3080': 75,
        'RX 7800 XT': 73, 'RX 6800 XT': 72, 'RTX 4070': 70, 'RX 7700 XT': 68, 
        # Средний сегмент
        'RTX 3070 Ti': 67, 'RTX 3070': 65, 'RX 6700 XT': 62, 'RTX 4060 Ti': 60, 
        'RTX 3060 Ti': 59, 'RTX 4060': 58, 'RTX 2080 Ti': 57, 'RX 7600': 52, 
        'Intel Arc A770': 50, 'RX 6600 XT': 49, 'RTX 3060': 48, 'Intel Arc A750': 45,
        # Бюджетный и прошлые поколения
        'GTX 1080 Ti': 45, 'RX 6600': 42, 'RTX 2060 Super': 42, 'RTX 2060': 40, 
        'RTX 3050': 38, 'GTX 1660 Super': 35, 'GTX 1070': 33, 'GTX 1660': 32, 
        'RX 5500 XT': 30, 'GTX 1060 (6GB)': 28, 'GTX 1650 Super': 26, 'GTX 1060 (3GB)': 24,
        # Начальный уровень и "затычки"
        'GTX 1650': 22, 'RX 580': 22, 'RX 570': 18, 'GTX 1050 Ti': 15, 'GTX 970': 14,
        'GTX 750 Ti': 9, 'RX 550': 7, 'GT 1030': 5, 'Intel Iris Xe': 8, 'UHD 730': 4
    },
    'cpus': {
        # Ультра-Энтузиасты
        'i9-14900K': 100, 'Ryzen 9 9950X': 100, 'Ryzen 7 7800X3D': 98, 'Ryzen 9 7950X': 96,
        'i9-13900K': 95, 'i7-14700K': 94, 'i7-13700K': 92, 'Ryzen 9 7900X': 90, 
        # High-End
        'i9-12900K': 88, 'Ryzen 9 5950X': 87, 'Ryzen 7 7700X': 85, 'i5-13600K': 82, 
        'Ryzen 7 5800X3D': 80, 'Ryzen 5 7600X': 78, 'Ryzen 5 7500F': 76, 'Ryzen 5 7600': 75, 
        # Средний сегмент
        'i7-12700K': 72, 'i5-13400F': 70, 'Ryzen 7 5800X': 68, 'i5-12400F': 62, 
        'Ryzen 5 5600X': 65, 'Ryzen 5 5600': 63, 'i9-11900K': 66, 'i7-10700K': 60,
        # Бюджетный сегмент
        'i5-11400F': 57, 'i5-10400F': 55, 'Ryzen 5 3600': 45, 'Ryzen 5 2600': 40,
        'i3-12100F': 50, 'i3-10100F': 43, 'i7-8700K': 42, 'i7-7700K': 35,
        # Старые поколения и серверные
        'Xeon E5-2678 v3': 35, 'i7-4790K': 25, 'i5-2500K': 18, 'FX-8350': 15, 
        'Pentium G5400': 12, 'Athlon 200GE': 10, 'Core 2 Quad Q6600': 5, 'Core 2 Duo': 2
    }
}

GAME_DIFFICULTY = {
    'Cyberpunk 2077': 0.7, 'Alan Wake 2': 0.6, 'Red Dead Redemption 2': 0.8, 
    'Hogwarts Legacy': 0.85, 'Minecraft (RTX)': 0.8, 'Warzone 2.0': 1.1, 
    'GTA V': 1.8, 'Genshin Impact': 2.0, 'Dota 2': 3.0, 'Counter-Strike 2': 3.5, 
    'Valorant': 4.0, 'Roblox': 5.0, 'Minecraft (Vanilla)': 6.0
}

LANGS = {
    'RU': {
        'title': 'Tz.ru — Benchmark Pro', 'game': 'Игра', 'gpu': 'Видеокарта', 'cpu': 'Процессор', 
        'ram': 'ОЗУ (ГБ)', 'preset': 'Графика', 'btn': 'РАССЧИТАТЬ FPS', 'budget': 'Умный подбор ПК', 
        'advice': 'Лучшая сборка за этот бюджет:',
        'err_budget': '❌ <b>Ошибка:</b> За эту сумму собрать рабочий ПК для игр невозможно. Минимальный адекватный бюджет начинается от ~ 150 USD.'
    },
    'EN': {
        'title': 'Tz.ru — Benchmark Pro', 'game': 'Game', 'gpu': 'GPU', 'cpu': 'CPU', 
        'ram': 'RAM (GB)', 'preset': 'Graphics', 'btn': 'CALCULATE FPS', 'budget': 'Smart PC Builder', 
        'advice': 'Best build for this budget:',
        'err_budget': '❌ <b>Error:</b> Impossible to build a gaming PC for this amount. The minimum viable budget starts around ~ 150 USD.'
    },
    'KZ': {
        'title': 'Tz.ru — Кәсіби бенчмарк', 'game': 'Ойын', 'gpu': 'Бейнекарта', 'cpu': 'Процессор', 
        'ram': 'ОЗУ (ГБ)', 'preset': 'Графика', 'btn': 'FPS ЕСЕПТЕУ', 'budget': 'Ақылды таңдау', 
        'advice': 'Осы бюджетке ең жақсы жинақ:',
        'err_budget': '❌ <b>Қате:</b> Бұл сомаға ойын ДК жинау мүмкін емес. Ең төменгі адекватты бюджет ~ 150 USD басталады.'
    }
}

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ t.title }}</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/animate.css/4.1.1/animate.min.css"/>
    <style>
        :root { --p: #3b82f6; --p-dark: #2563eb; --s: #10b981; --err: #ef4444; --bg: #0f172a; --card: #1e293b; --text: #f1f5f9; }
        body { background: var(--bg); font-family: 'Inter', system-ui, sans-serif; margin: 0; color: var(--text); overflow-x: hidden; }
        
        .nav { background: rgba(30, 41, 59, 0.8); backdrop-filter: blur(10px); padding: 15px 10%; display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #334155; position: sticky; top:0; z-index:100; }
        .logo { font-size: 24px; font-weight: 800; color: var(--p); text-decoration: none; letter-spacing: -1px; }
        
        .lang-btn { background: #334155; border: none; padding: 8px 16px; border-radius: 8px; cursor: pointer; color: #94a3b8; transition: 0.3s; font-weight: 600; }
        .lang-btn.active { background: var(--p); color: white; box-shadow: 0 0 15px rgba(59, 130, 246, 0.5); }

        .container { max-width: 1000px; margin: 40px auto; padding: 0 20px; }
        
        .card { background: var(--card); padding: 40px; border-radius: 28px; border: 1px solid #334155; box-shadow: 0 25px 50px -12px rgba(0,0,0,0.5); }
        
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 25px; margin-bottom: 25px; }
        
        label { display: block; margin-bottom: 10px; font-weight: 500; font-size: 14px; color: #94a3b8; text-transform: uppercase; letter-spacing: 1px; }
        
        select, input { 
            width: 100%; padding: 15px; background: #0f172a; border: 1px solid #334155; border-radius: 14px; 
            color: white; font-size: 16px; transition: all 0.3s ease; box-sizing: border-box; outline: none;
        }
        select:focus, input:focus { border-color: var(--p); box-shadow: 0 0 0 4px rgba(59, 130, 246, 0.1); }

        .search-box { border-bottom-left-radius: 0; border-bottom-right-radius: 0; border-bottom: none; }
        .select-scroll { border-top-left-radius: 0; border-top-right-radius: 0; height: 150px; }

        .btn-main { 
            background: linear-gradient(135deg, var(--p), var(--p-dark)); color: white; border: none; padding: 20px; 
            width: 100%; border-radius: 16px; font-weight: 700; font-size: 18px; cursor: pointer; 
            transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275); 
        }
        .btn-main:hover { transform: scale(1.02); box-shadow: 0 15px 30px rgba(37, 99, 235, 0.4); }

        .result-box { 
            margin-top: 40px; padding: 30px; border-radius: 24px; background: linear-gradient(145deg, #1e293b, #0f172a);
            border: 2px solid var(--p); animation: zoomIn 0.5s; text-align: center;
        }
        
        .fps-value { font-size: 72px; font-weight: 900; background: linear-gradient(to right, #fff, var(--p)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin: 10px 0; }

        /* Custom Scrollbar */
        .select-scroll::-webkit-scrollbar { width: 6px; }
        .select-scroll::-webkit-scrollbar-thumb { background: #334155; border-radius: 10px; }

        .advice-box { margin-top:20px; padding:20px; background:#0f172a; border-radius:16px; border-left:4px solid var(--s); }
        .advice-error { border-left-color: var(--err); background: rgba(239, 68, 68, 0.1); }
    </style>
</head>
<body>

<nav class="nav">
    <a href="/" class="logo">TZ<span style="color:#fff">.PRO</span></a>
    <div style="display:flex; gap:8px;">
        <button onclick="setL('RU')" class="lang-btn {% if lang == 'RU' %}active{% endif %}">RU</button>
        <button onclick="setL('EN')" class="lang-btn {% if lang == 'EN' %}active{% endif %}">EN</button>
        <button onclick="setL('KZ')" class="lang-btn {% if lang == 'KZ' %}active{% endif %}">KZ</button>
    </div>
</nav>

<div class="container animate__animated animate__fadeIn">
    <div class="card">
        <form method="POST" id="mainForm">
            <input type="hidden" name="lang" id="LInput" value="{{ lang }}">
            
            <div class="grid">
                <div>
                    <label>{{ t.game }}</label>
                    <select name="game">
                        {% for g in games %}<option value="{{ g }}" {% if s_game == g %}selected{% endif %}>{{ g }}</option>{% endfor %}
                    </select>
                </div>
                <div>
                    <label>{{ t.preset }}</label>
                    <select name="preset">
                        <option value="1.6" {% if s_pre == '1.6' %}selected{% endif %}>Low (Max Performance)</option>
                        <option value="1.0" {% if s_pre == '1.0' %}selected{% endif %}>High (Balanced)</option>
                        <option value="0.7" {% if s_pre == '0.7' %}selected{% endif %}>Ultra (Quality)</option>
                    </select>
                </div>
            </div>

            <div class="grid">
                <div>
                    <label>{{ t.gpu }}</label>
                    <input type="text" class="search-box" placeholder="🔍 Быстрый поиск..." onkeyup="fltr(this, 'gS')">
                    <select name="gpu" id="gS" class="select-scroll" size="5">
                        {% for g in hw.gpus %}<option value="{{ g }}" {% if s_gpu == g %}selected{% endif %}>{{ g }}</option>{% endfor %}
                    </select>
                </div>
                <div>
                    <label>{{ t.cpu }}</label>
                    <input type="text" class="search-box" placeholder="🔍 Быстрый поиск..." onkeyup="fltr(this, 'cS')">
                    <select name="cpu" id="cS" class="select-scroll" size="5">
                        {% for c in hw.cpus %}<option value="{{ c }}" {% if s_cpu == c %}selected{% endif %}>{{ c }}</option>{% endfor %}
                    </select>
                </div>
            </div>

            <div style="margin-bottom: 25px;">
                <label>{{ t.ram }}</label>
                <input type="number" name="ram" value="{{ s_ram }}" min="2" max="256">
            </div>

            <button type="submit" name="calc" class="btn-main">{{ t.btn }}</button>
        </form>

        {% if fps %}
        <div class="result-box">
            <div style="color: var(--p); font-weight: bold; text-transform: uppercase; letter-spacing: 2px;">Estimated Performance</div>
            <div class="fps-value">{{ fps }} FPS</div>
            <div style="color: #94a3b8">Стабильность системы (1% Low): <span style="color: var(--s)">{{ stab }}%</span></div>
        </div>
        {% endif %}

        <div style="margin-top: 50px; padding-top: 40px; border-top: 1px solid #334155;">
            <h3 style="margin-top: 0; color: var(--s);">💎 {{ t.budget }}</h3>
            <form method="POST" style="display:flex; gap:12px;">
                <input type="hidden" name="lang" value="{{ lang }}">
                <input type="number" name="b_val" placeholder="Сумма" required style="flex:2;" min="1">
                <select name="curr" style="flex:1;">
                    <option value="USD">$ USD</option>
                    <option value="RUB">₽ RUB</option>
                    <option value="KZT">₸ KZT</option>
                </select>
                <button type="submit" name="budget_btn" class="btn-main" style="width:auto; background:var(--s);">GO</button>
            </form>
            
            {% if advice %}
            <div class="animate__animated animate__fadeInUp advice-box {% if is_error %}advice-error{% endif %}">
                {% if not is_error %}<div style="color:var(--s); margin-bottom:10px; font-weight:bold;">{{ t.advice }}</div>{% endif %}
                <div style="line-height:1.6; color:#cbd5e1;">{{ advice | safe }}</div>
            </div>
            {% endif %}
        </div>
    </div>
</div>

<script>
    function setL(l) { document.getElementById('LInput').value = l; document.getElementById('mainForm').submit(); }
    function fltr(input, id) {
        var f = input.value.toUpperCase();
        var s = document.getElementById(id);
        var opt = s.getElementsByTagName("option");
        for (var i = 0; i < opt.length; i++) {
            opt[i].style.display = opt[i].text.toUpperCase().indexOf(f) > -1 ? "" : "none";
        }
    }
</script>
</body>
</html>
'''

@app.route('/', methods=['GET', 'POST'])
def home():
    l = request.form.get('lang', 'RU')
    res = {'fps': None, 'stab': 0, 'advice': None, 'is_error': False}
    
    # Defaults
    sels = {
        's_game': request.form.get('game', 'Cyberpunk 2077'),
        's_gpu': request.form.get('gpu', 'RTX 3060'),
        's_cpu': request.form.get('cpu', 'i5-12400F'),
        's_ram': request.form.get('ram', '16'),
        's_pre': request.form.get('preset', '1.0')
    }

    if request.method == 'POST':
        if 'calc' in request.form:
            # ИСПРАВЛЕНИЕ ТВОЕЙ ОШИБКИ: проверка на пустые значения
            s_pre_val = request.form.get('preset', '1.0')
            preset_m = float(s_pre_val)
            
            gpu_p = HARDWARE['gpus'].get(sels['s_gpu'], 30)
            cpu_p = HARDWARE['cpus'].get(sels['s_cpu'], 30)
            game_mult = GAME_DIFFICULTY.get(sels['s_game'], 1.0)
            
            base_fps = gpu_p * 1.8 
            bottleneck = min(1.0, (cpu_p / max(1, gpu_p)) * 1.2)
            
            ram_val = int(sels['s_ram']) if sels['s_ram'].isdigit() else 8
            ram_m = 1.0
            if ram_val < 8: ram_m = 0.4
            elif ram_val < 16: ram_m = 0.85
            
            final_fps = int(base_fps * game_mult * preset_m * bottleneck * ram_m)
            res['fps'] = min(999, max(1, final_fps))
            
            stab_calc = 70 + (cpu_p * 0.3) - ((1.0 - bottleneck) * 30)
            res['stab'] = int(min(99, max(15, stab_calc)))

        if 'budget_btn' in request.form:
            b_str = request.form.get('b_val', '0')
            b = int(b_str) if b_str.isdigit() else 0
            curr = request.form.get('curr', 'USD')
            
            rates = {'USD': 1, 'RUB': 92, 'KZT': 450}
            b_usd = b / rates.get(curr, 1)

            if b_usd < 150:
                res['is_error'] = True
                res['advice'] = LANGS[l]['err_budget']
            elif b_usd < 350:
                res['advice'] = "📦 <b>Ультра-бюджет / Б/У рынок:</b><br>• Б/У RX 580 (8GB)<br>• Б/У Ryzen 5 2600 или i3-10100F<br>• 16GB RAM DDR4"
            elif b_usd < 650:
                res['advice'] = "⚡ <b>Народный гейминг 1080p:</b><br>• RX 6600 (8GB) или RTX 3050<br>• Core i3-12100F<br>• 16GB RAM DDR4"
            elif b_usd < 1000:
                res['advice'] = "🔥 <b>Оптимальный выбор 1080p/1440p:</b><br>• RTX 4060 (8GB) или RX 7600<br>• Ryzen 5 5600 или i5-12400F<br>• 32GB RAM DDR4"
            elif b_usd < 1600:
                res['advice'] = "🚀 <b>Серьезный уровень 1440p:</b><br>• RTX 4070 Super<br>• Ryzen 5 7500F<br>• 32GB RAM DDR5 6000MHz"
            elif b_usd < 2500:
                res['advice'] = "💎 <b>High-End 4K:</b><br>• RTX 4080 Super<br>• Ryzen 7 7800X3D<br>• 32GB RAM DDR5 6000MHz (CL30)"
            else:
                res['advice'] = "👑 <b>Ультимативная мощь (Без компромиссов):</b><br>• RTX 4090 (24GB)<br>• Core i9-14900K или Ryzen 9 9950X<br>• 64GB RAM DDR5"

    return render_template_string(HTML_TEMPLATE, t=LANGS[l], lang=l, hw=HARDWARE, games=list(GAME_DIFFICULTY.keys()), **res, **sels)

# ДОБАВЛЕНО: универсальный запуск
if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)