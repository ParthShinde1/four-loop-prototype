import google.generativeai as genai
from nicegui import ui
import asyncio
import inspect
import os

# Set page background color
ui.add_css('''
body { background-color: #F0F7FF; }
.bg-icons {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: -1;
}
.bg-icons .icon {
  position: absolute;
  font-size: 4rem;
  opacity: 0.2;
  color: black;
  filter: grayscale(100%);
}
canvas {
  cursor: crosshair;
  touch-action: none;
}
''')

# Read Gemini API key from env var if available
API_KEY = os.getenv('GEMINI_API_KEY')
if API_KEY:
    genai.configure(api_key=API_KEY)

# --- CONFIGURATION ---
model = genai.GenerativeModel('gemini-2.5-flash')

class CogniSetApp:
    def __init__(self):
        self.page = 'home'
        self.mood = ''
        self.physical_category = ''
        self.ai_content = ''
        self.balloon_size = 100
        self.balloon_popped = False
        self.popped_count = 0

app_state = CogniSetApp()

# --- GEMINI API HELPER ---
async def fetch_health_data(prompt):
    """Fetches text and image links from Gemini."""
    full_prompt = prompt + " Please format the response in clean Markdown. Use images in this format: ![image](https://pollinations.ai/p/RELEVANT_KEYWORDS_HERE?width=600&height=400&seed=42)"

    # If the API key was not set, return helpful sample content so the UI still works
    if not API_KEY:
        return (
            "## Sample Response (no Gemini API key configured)\n"
            "Here are sample items to show how the content will appear:\n\n"
            "- **Yoga**: Downward Dog — Benefits & steps.\n"
            "- **Exercise**: 10-minute HIIT routine.\n\n"
            "![image](https://pollinations.ai/p/sample-yoga?width=600&height=400&seed=42)"
        )

    try:
        # Call Gemini sync or async depending on what the library provides
        if inspect.iscoroutinefunction(model.generate_content):
            response = await model.generate_content(full_prompt)
        else:
            response = await asyncio.to_thread(model.generate_content, full_prompt)
        return response.text
    except Exception as e:
        return f"Error connecting to Gemini: {e}"

# --- NAVIGATION ---
def navigate(new_page):
    app_state.page = new_page
    app_state.ai_content = '' # Reset AI content on nav
    render_layout.refresh()

# --- UI SECTIONS ---
@ui.refreshable
def render_layout():
    # Header moved to top-level to satisfy NiceGUI layout rules

    # 1. HOME PAGE
    if app_state.page == 'home':
        with ui.column().classes('w-full items-center p-10 gap-6'):
            ui.label('Welcome to CogniSet').classes('text-h3 text-center')
            ui.label('Select a platform to begin your wellness journey:').classes('text-lg')
            with ui.row().classes('gap-8'):
                ui.button('Mental Health', on_click=lambda: navigate('mental_mood')).props('size=lg color=indigo-7')
                ui.button('Physical Health', on_click=lambda: navigate('physical_main')).props('size=lg color=indigo-7')

    # 2. MENTAL HEALTH: MOOD SELECTION
    elif app_state.page == 'mental_mood':
        with ui.column().classes('w-full items-center p-10'):
            ui.label('How are you feeling?').classes('text-h4 q-mb-md')
            with ui.row().classes('gap-4'):
                moods = [('Happy 😁', 'green'), ('Sad 😔', 'blue'), ('Anxious 😰', 'amber'), ('Angry 😡', 'red'), ('Pleasant 🙂', 'teal')]
                for label, color in moods:
                    ui.button(label, on_click=lambda l=label: [setattr(app_state, 'mood', l), navigate('mental_activity')]).props(f'color={color} rounded lg')
            ui.button('Back', on_click=lambda: navigate('home')).props('flat icon=arrow_back')

    # 3. MENTAL HEALTH: ACTIVITY
    elif app_state.page == 'mental_activity':
        with ui.column().classes('w-full items-center p-10'):
            ui.label(f'Feeling {app_state.mood}').classes('text-h5')
            ui.label('What do you want to do?').classes('text-h4 q-mb-md')
            with ui.column().classes('gap-3 w-64'):
                activities = ["Games-5", "Songs according to mood", "Drawing", "Go for a walk"]
                for act in activities:
                    if act == "Games-5":
                        ui.button(act, on_click=lambda: navigate('mental_games_menu')).props('outline color=indigo')
                    elif act == "Songs according to mood":
                        ui.button(act, on_click=lambda: navigate('mental_songs')).props('outline color=indigo')
                    elif act == "Drawing":
                        ui.button(act, on_click=lambda: navigate('mental_drawing')).props('outline color=indigo')
                    else:
                        ui.button(act, on_click=lambda: navigate('mental_rate')).props('outline color=indigo')
            ui.button('Back', on_click=lambda: navigate('mental_mood')).props('flat icon=arrow_back')

    # 3.4 MENTAL HEALTH: GAMES MENU
    elif app_state.page == 'mental_games_menu':
        with ui.column().classes('w-full items-center p-10'):
            ui.label('Mindful Games').classes('text-h4 q-mb-md')
            with ui.column().classes('gap-3 w-64'):
                ui.button('Stress Balloon Pop 🎈', on_click=lambda: [setattr(app_state, 'balloon_size', 100), setattr(app_state, 'balloon_popped', False), navigate('mental_game')]).props('color=pink-4 rounded lg')
                ui.button('Virtual Bubble Wrap 🫧', on_click=lambda: [setattr(app_state, 'popped_count', 0), navigate('mental_bubble_wrap')]).props('color=cyan-4 rounded lg')
            ui.button('Back', on_click=lambda: navigate('mental_activity')).props('flat icon=arrow_back')

    # 3.5 MENTAL HEALTH: BALLOON GAME
    elif app_state.page == 'mental_game':
        with ui.column().classes('w-full items-center p-10'):
            ui.label('Stress Balloon Game').classes('text-h4 q-mb-md')
            ui.label('Write your worry on the balloon...').classes('text-xl')
            ui.input(placeholder='e.g., Exam stress').classes('q-mb-md w-64')
            
            def inflate():
                app_state.balloon_size += 20
                if app_state.balloon_size > 300:
                    app_state.balloon_popped = True
                    ui.notify('Stress Released!', type='positive')
                render_layout.refresh()

            with ui.row().style('height: 350px; width: 100%; align-items: center; justify-content: center;'):
                if not app_state.balloon_popped:
                    ui.card().style(f'width: {app_state.balloon_size}px; height: {app_state.balloon_size}px; border-radius: 50%; background-color: #ff6666; transition: all 0.2s ease;')
                else:
                    ui.label('Stress Released! 💨').classes('text-3xl font-bold text-green-600')

            if not app_state.balloon_popped:
                ui.button('Inflate & Release', on_click=inflate).classes('mt-5').props('color=red')
            else:
                ui.button('Play Again', on_click=lambda: [setattr(app_state, 'balloon_size', 100), setattr(app_state, 'balloon_popped', False), render_layout.refresh()]).classes('mt-5').props('color=green')
            
            ui.button('Back', on_click=lambda: navigate('mental_games_menu')).props('flat icon=arrow_back q-mt-lg')

    # 3.6 MENTAL HEALTH: BUBBLE WRAP GAME
    elif app_state.page == 'mental_bubble_wrap':
        with ui.column().classes('w-full items-center p-10'):
            ui.label('Virtual Bubble Wrap').classes('text-h4 text-slate-700')
            ui.label('Tap to release stress').classes('text-slate-500 mb-4')
            
            counter_label = ui.label(f'Bubbles Popped: {app_state.popped_count}').classes('text-xl font-mono mb-6')
            
            def pop_bubble(btn):
                if 'bg-slate-300' not in btn._classes:
                    btn.classes(remove='bg-blue-400 shadow-lg', add='bg-slate-300 shadow-inner')
                    btn.props('disable')
                    app_state.popped_count += 1
                    counter_label.set_text(f'Bubbles Popped: {app_state.popped_count}')
                    ui.notify('Pop!', duration=0.2, position='bottom-right', close_button=False)

            with ui.grid(columns=6).classes('gap-4 p-4 bg-white rounded-xl shadow-xl'):
                for _ in range(36):
                    b = ui.button('').classes('w-12 h-12 rounded-full bg-blue-400 shadow-lg transition-all active:scale-90')
                    b.on('click', lambda e, btn=b: pop_bubble(btn))
            
            ui.button('Get Fresh Sheet', on_click=lambda: [setattr(app_state, 'popped_count', 0), render_layout.refresh()]).classes('mt-8').props('outline')
            ui.button('Back', on_click=lambda: navigate('mental_games_menu')).props('flat icon=arrow_back q-mt-md')

    # 3.7 MENTAL HEALTH: SONGS
    elif app_state.page == 'mental_songs':
        with ui.column().classes('w-full items-center p-10'):
            ui.label(f'Playlist for {app_state.mood}').classes('text-h4 q-mb-sm')
            
            subtitles = {
                'Happy 😁': "Stay Happy & Energized",
                'Sad 😔': "Comfort → Hope",
                'Anxious 😰': "Calm → Grounded",
                'Angry 😡': "Release → Control",
                'Pleasant 🙂': "Peaceful → Balanced"
            }
            ui.label(subtitles.get(app_state.mood, "")).classes('text-xl text-indigo-500 q-mb-lg')

            song_data = {
                'Happy 😁': [
                    "Happy – Pharrell Williams", "Good as Hell – Lizzo", 
                    "Uptown Funk – Bruno Mars", "Ilahi – Yeh Jawaani Hai Deewani", 
                    "Zinda – Bhaag Milkha Bhaag"
                ],
                'Sad 😔': [
                    "Fix You – Coldplay", "Let It Be – The Beatles", 
                    "Channa Mereya (Soft Version) – Arijit Singh", "Agar Tum Saath Ho (Reprise) – Alka Yagnik", 
                    "Kar Har Maidaan Fateh – Sanju"
                ],
                'Anxious 😰': [
                    "Weightless – Marconi Union", "Breathe Me – Sia", 
                    "River – Leon Bridges", "Sham – Aisha", 
                    "Kun Faya Kun – Rockstar"
                ],
                'Angry 😡': [
                    "Lose Yourself – Eminem", "Stronger – Kanye West", 
                    "Believer – Imagine Dragons", "Sultan (Title Track) – Sultan", 
                    "Lakshya (Title Track) – Lakshya"
                ],
                'Pleasant 🙂': [
                    "Here Comes the Sun – The Beatles", "Better Together – Jack Johnson", 
                    "Bloom – The Paper Kites", "Iktara – Wake Up Sid", 
                    "Phir Le Aaya Dil (Reprise) – Arijit Singh"
                ]
            }
            
            with ui.list().classes('w-full max-w-md bg-white rounded-lg shadow-lg'):
                for song in song_data.get(app_state.mood, []):
                    with ui.item():
                        with ui.item_section().props('avatar'):
                            ui.icon('music_note', color='indigo')
                        with ui.item_section():
                            ui.label(song).classes('text-lg')
            
            ui.button('Back', on_click=lambda: navigate('mental_activity')).props('flat icon=arrow_back q-mt-lg')

    # 3.8 MENTAL HEALTH: DRAWING
    elif app_state.page == 'mental_drawing':
        with ui.column().classes('w-full items-center p-4'):
            ui.label('Expression Board').classes('text-2xl font-bold text-slate-700')
            ui.label('Scribble, draw, or vent your feelings here.').classes('text-slate-500 mb-4')

            # Control Row: Colors and Clear Button
            with ui.row().classes('items-center gap-4 mb-4'):
                # We use on_change to update JS variables for smoother performance
                ui.color_input(label='Brush Color', value='#3b82f6', 
                             on_change=lambda e: ui.run_javascript(f'window.drawColor = "{e.value}"')).classes('w-32')
                ui.slider(min=1, max=20, value=5, 
                        on_change=lambda e: ui.run_javascript(f'window.drawWidth = {e.value}')).classes('w-32')
                ui.button('Clear Board', on_click=lambda: ui.run_javascript('clearCanvas()')).props('outline color=red')
                ui.button('Save', on_click=lambda: ui.run_javascript('downloadCanvas()')).props('icon=download color=green')

            # The Whiteboard (HTML Canvas)
            ui.html('''
                <canvas id="whiteboard" width="700" height="400" 
                    style="border: 2px solid #cbd5e1; border-radius: 12px; background: white; box-shadow: 0 10px 15px -3px rgb(0 0 0 / 0.1);">
                </canvas>
            ''', sanitize=False)

            # JavaScript logic for drawing
            ui.run_javascript('''
                function initDrawing() {
                    const canvas = document.getElementById('whiteboard');
                    if (!canvas) {
                        setTimeout(initDrawing, 100); // Retry if not found
                        return;
                    }
                    
                    const ctx = canvas.getContext('2d');
                    window.drawColor = window.drawColor || '#3b82f6';
                    window.drawWidth = window.drawWidth || 5;
                    let drawing = false;

                    function getPos(e) {
                        const rect = canvas.getBoundingClientRect();
                        let clientX = e.clientX;
                        let clientY = e.clientY;
                        if (e.touches && e.touches.length > 0) {
                            clientX = e.touches[0].clientX;
                            clientY = e.touches[0].clientY;
                        }
                        return {
                            x: clientX - rect.left,
                            y: clientY - rect.top
                        };
                    }

                    function start(e) {
                        e.preventDefault();
                        drawing = true;
                        const pos = getPos(e);
                        ctx.beginPath();
                        ctx.moveTo(pos.x, pos.y);
                    }

                    function draw(e) {
                        if (!drawing) return;
                        e.preventDefault();
                        const pos = getPos(e);
                        ctx.lineWidth = window.drawWidth;
                        ctx.lineCap = 'round';
                        ctx.strokeStyle = window.drawColor;
                        
                        ctx.lineTo(pos.x, pos.y);
                        ctx.stroke();
                        ctx.beginPath();
                        ctx.moveTo(pos.x, pos.y);
                    }

                    function stop() {
                        drawing = false;
                        ctx.beginPath();
                    }

                    window.clearCanvas = () => ctx.clearRect(0, 0, canvas.width, canvas.height);
                    window.downloadCanvas = () => {
                        const link = document.createElement('a');
                        link.download = 'my-drawing.png';
                        link.href = canvas.toDataURL();
                        link.click();
                    };

                    canvas.addEventListener('mousedown', start);
                    canvas.addEventListener('mousemove', draw);
                    canvas.addEventListener('mouseup', stop);
                    canvas.addEventListener('mouseout', stop);
                    
                    canvas.addEventListener('touchstart', start, {passive: false});
                    canvas.addEventListener('touchmove', draw, {passive: false});
                    canvas.addEventListener('touchend', stop);
                }
                initDrawing();
            ''')
            
            ui.button('Back', on_click=lambda: navigate('mental_activity')).props('flat icon=arrow_back q-mt-md')

    # 4. MENTAL HEALTH: RATING
    elif app_state.page == 'mental_rate':
        with ui.column().classes('w-full items-center p-10'):
            ui.label('Rate your mood now').classes('text-h4 q-mb-md')
            ui.rating(value=3).classes('text-5xl')
            ui.button('Finish', on_click=lambda: [ui.notify('Stay Mindful!'), navigate('home')]).props('color=indigo-9 q-mt-lg')

    # 5. PHYSICAL HEALTH: MAIN MENU
    elif app_state.page == 'physical_main':
        with ui.column().classes('w-full items-center p-10 gap-6'):
            ui.label('Physical Health Platform').classes('text-h3')
            with ui.row().classes('gap-6'):
                categories = [('Meditation/Yoga 🧘', 'yoga'), ('Exercise 🏃', 'exercise'), ('Food & Diet 🥗', 'food')]
                for label, key in categories:
                    ui.button(label, on_click=lambda k=key: start_physical_flow(k)).props('color=indigo-7 rounded lg')
            ui.button('Back', on_click=lambda: navigate('home')).props('flat icon=arrow_back')

    # 6. PHYSICAL HEALTH: AI VIEW
    elif app_state.page == 'physical_view':
        with ui.column().classes('w-full items-center p-10'):
            ui.label(f'Your {app_state.physical_category.capitalize()} Guide').classes('text-h4 q-mb-md')
            
            if not app_state.ai_content:
                ui.spinner(size='lg')
            else:
                with ui.card().classes('w-full max-w-4xl p-6 shadow-lg'):
                    ui.markdown(app_state.ai_content)
            
            ui.button('Back', on_click=lambda: navigate('physical_main')).props('flat icon=arrow_back q-mt-md')

# --- LOGIC ---
async def start_physical_flow(category):
    app_state.physical_category = category
    navigate('physical_view')
    
    prompts = {
        'yoga': "Suggest 3 yoga asanas with their benefits, impact, and step-by-step instructions. Include a relevant picture for each.",
        'exercise': "Suggest a specific workout routine. Specify how much time each exercise should be done. Include pictures showing the exercises.",
        'food': "Provide healthy diet recipes. Include calorie counts, pictures of the food, and the correct time to eat each meal."
    }
    
    app_state.ai_content = await fetch_health_data(prompts[category])
    render_layout.refresh()

# Start the App
with ui.header().classes('bg-teal-9 text-white items-center justify-between'):
    ui.label('CogniSet').classes('text-2xl font-bold cursor-pointer').on('click', lambda: navigate('home'))
    ui.label('Focus. Flow. Syncify').classes('text-sm italic')

ui.html('''<div class="bg-icons">
<span class="icon" style="top: 10%; left: 10%;">🧠</span>
<span class="icon" style="top: 20%; right: 15%;">🏃</span>
<span class="icon" style="bottom: 30%; left: 20%;">🎧</span>
<span class="icon" style="top: 50%; right: 10%;">🌳</span>
<span class="icon" style="bottom: 20%; left: 50%;">💪</span>
<span class="icon" style="top: 70%; left: 30%;">🧘</span>
<span class="icon" style="bottom: 10%; right: 30%;">🏋️</span>
<span class="icon" style="top: 40%; left: 70%;">🍎</span>
<span class="icon" style="bottom: 50%; right: 50%;">💧</span>
<span class="icon" style="top: 80%; right: 5%;">❤️</span>

<span class="icon" style="top: 15%; left: 45%;">🥗</span>
<span class="icon" style="top: 30%; left: 5%;">🚴</span>
<span class="icon" style="bottom: 5%; left: 5%;">🛌</span>
<span class="icon" style="top: 60%; right: 25%;">⏰</span>
<span class="icon" style="top: 5%; right: 40%;">🌞</span>
<span class="icon" style="bottom: 40%; left: 80%;">🥬</span>
<span class="icon" style="top: 25%; left: 60%;">🥛</span>
<span class="icon" style="bottom: 15%; left: 10%;">🤸</span>
<span class="icon" style="top: 85%; left: 60%;">🛀</span>
<span class="icon" style="top: 35%; right: 45%;">🎵</span>
</div>''', sanitize=False)

with ui.column().classes('w-full items-center'):
    render_layout()

ui.run(title='CogniSet', port=int(os.environ.get('PORT', 8080)), storage_secret='some-secret-key')