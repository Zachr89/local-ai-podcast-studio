"""FastAPI web server for podcast generation."""
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import tempfile
import stripe

from .config import settings
from .extractor import ContentExtractor
from .scripter import DialogueScripter
from .synthesizer import PodcastSynthesizer


# Initialize Stripe
if settings.stripe_secret_key:
    stripe.api_key = settings.stripe_secret_key

app = FastAPI(title="Local AI Podcast Studio", version="0.1.0")

# Initialize components
extractor = ContentExtractor(max_length=settings.max_article_length)
scripter = DialogueScripter()
synthesizer = None  # Lazy load


def get_synthesizer():
    """Lazy load TTS model (heavy operation)."""
    global synthesizer
    if synthesizer is None:
        synthesizer = PodcastSynthesizer(model_name=settings.tts_model)
    return synthesizer


@app.get("/", response_class=HTMLResponse)
async def index():
    """Serve main web interface."""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Local AI Podcast Studio</title>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { 
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            .container {
                max-width: 700px;
                margin: 0 auto;
                background: white;
                border-radius: 20px;
                padding: 40px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            }
            h1 { 
                color: #2d3748; 
                margin-bottom: 10px;
                font-size: 2em;
            }
            .subtitle {
                color: #718096;
                margin-bottom: 30px;
                font-size: 0.95em;
            }
            .input-group {
                margin-bottom: 20px;
            }
            label {
                display: block;
                margin-bottom: 8px;
                color: #4a5568;
                font-weight: 600;
                font-size: 0.9em;
            }
            input[type="text"], input[type="file"] {
                width: 100%;
                padding: 12px;
                border: 2px solid #e2e8f0;
                border-radius: 8px;
                font-size: 1em;
                transition: border-color 0.2s;
            }
            input:focus {
                outline: none;
                border-color: #667eea;
            }
            button {
                width: 100%;
                padding: 14px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 1.1em;
                font-weight: 600;
                cursor: pointer;
                transition: transform 0.2s, box-shadow 0.2s;
            }
            button:hover {
                transform: translateY(-2px);
                box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
            }
            button:disabled {
                opacity: 0.6;
                cursor: not-allowed;
                transform: none;
            }
            .status {
                margin-top: 20px;
                padding: 15px;
                border-radius: 8px;
                display: none;
            }
            .status.show {
                display: block;
            }
            .status.loading {
                background: #edf2f7;
                color: #2d3748;
            }
            .status.success {
                background: #c6f6d5;
                color: #22543d;
            }
            .status.error {
                background: #fed7d7;
                color: #742a2a;
            }
            .tabs {
                display: flex;
                gap: 10px;
                margin-bottom: 20px;
            }
            .tab {
                flex: 1;
                padding: 10px;
                background: #f7fafc;
                border: 2px solid #e2e8f0;
                border-radius: 8px;
                text-align: center;
                cursor: pointer;
                font-weight: 600;
                color: #718096;
                transition: all 0.2s;
            }
            .tab.active {
                background: #667eea;
                color: white;
                border-color: #667eea;
            }
            .tab-content {
                display: none;
            }
            .tab-content.active {
                display: block;
            }
            .feature-list {
                margin-top: 30px;
                padding-top: 30px;
                border-top: 2px solid #e2e8f0;
            }
            .feature {
                display: flex;
                align-items: center;
                margin-bottom: 15px;
                color: #4a5568;
            }
            .feature::before {
                content: "✓";
                display: inline-block;
                width: 24px;
                height: 24px;
                background: #667eea;
                color: white;
                border-radius: 50%;
                text-align: center;
                line-height: 24px;
                margin-right: 12px;
                font-weight: bold;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎙️ Local AI Podcast Studio</h1>
            <p class="subtitle">Transform articles into natural podcast episodes—100% locally</p>
            
            <div class="tabs">
                <div class="tab active" onclick="switchTab('url')">From URL</div>
                <div class="tab" onclick="switchTab('file')">Upload File</div>
            </div>
            
            <form id="podcast-form" onsubmit="generatePodcast(event)">
                <div id="url-content" class="tab-content active">
                    <div class="input-group">
                        <label for="url">Article URL</label>
                        <input type="text" id="url" name="url" placeholder="https://example.com/article">
                    </div>
                </div>
                
                <div id="file-content" class="tab-content">
                    <div class="input-group">
                        <label for="file">Upload PDF, Markdown, or Text</label>
                        <input type="file" id="file" name="file" accept=".pdf,.md,.txt">
                    </div>
                </div>
                
                <button type="submit" id="submit-btn">Generate Podcast</button>
            </form>
            
            <div id="status" class="status"></div>
            
            <div class="feature-list">
                <div class="feature">100% local processing—your content never leaves your machine</div>
                <div class="feature">Natural two-host dialogue with realistic transitions</div>
                <div class="feature">No usage limits or API costs</div>
                <div class="feature">Export as high-quality audio files</div>
            </div>
        </div>
        
        <script>
            let currentTab = 'url';
            
            function switchTab(tab) {
                currentTab = tab;
                document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
                document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
                event.target.classList.add('active');
                document.getElementById(tab + '-content').classList.add('active');
            }
            
            async function generatePodcast(event) {
                event.preventDefault();
                
                const statusDiv = document.getElementById('status');
                const submitBtn = document.getElementById('submit-btn');
                
                statusDiv.className = 'status loading show';
                statusDiv.textContent = 'Generating podcast... This may take 2-5 minutes.';
                submitBtn.disabled = true;
                
                try {
                    const formData = new FormData();
                    
                    if (currentTab === 'url') {
                        const url = document.getElementById('url').value;
                        if (!url) throw new Error('Please enter a URL');
                        formData.append('url', url);
                    } else {
                        const file = document.getElementById('file').files[0];
                        if (!file) throw new Error('Please select a file');
                        formData.append('file', file);
                    }
                    
                    const response = await fetch('/generate', {
                        method: 'POST',
                        body: formData
                    });
                    
                    if (!response.ok) {
                        const error = await response.json();
                        throw new Error(error.detail || 'Generation failed');
                    }
                    
                    const result = await response.json();
                    
                    statusDiv.className = 'status success show';
                    statusDiv.innerHTML = `
                        <strong>Success!</strong> Podcast generated.<br>
                        <a href="/download/${result.filename}" style="color: #22543d; font-weight: bold;">
                            Download ${result.filename}
                        </a>
                    `;
                    
                } catch (error) {
                    statusDiv.className = 'status error show';
                    statusDiv.textContent = 'Error: ' + error.message;
                } finally {
                    submitBtn.disabled = false;
                }
            }
        </script>
    </body>
    </html>
    """
    return html


@app.post("/generate")
async def generate_podcast(
    url: str = Form(None),
    file: UploadFile = File(None)
):
    """Generate podcast from URL or uploaded file."""
    try:
        # Extract content
        if url:
            content_data = extractor.extract(url, is_url=True)
        elif file:
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix=file.filename) as temp:
                temp.write(await file.read())
                temp_path = temp.name
            
            content_data = extractor.extract(temp_path, is_url=False)
            Path(temp_path).unlink()  # Clean up
        else:
            raise HTTPException(status_code=400, detail="Either URL or file required")
        
        # Generate script
        script = scripter.generate_script(
            title=content_data['title'],
            content=content_data['content']
        )
        
        # Synthesize audio
        synth = get_synthesizer()
        output_file = synth.synthesize_podcast(
            script=script,
            output_path=settings.output_dir,
            title=content_data['title']
        )
        
        return {
            'success': True,
            'filename': output_file.name,
            'title': content_data['title']
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/download/{filename}")
async def download_podcast(filename: str):
    """Download generated podcast file."""
    file_path = settings.output_dir / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=file_path,
        media_type="audio/wav",
        filename=filename
    )


# Stripe checkout endpoints (monetization)

@app.post("/create-checkout-session")
async def create_checkout_session():
    """Create Stripe checkout session for Pro tier."""
    if not settings.stripe_secret_key:
        raise HTTPException(status_code=501, detail="Payments not configured")
    
    try:
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'usd',
                    'product_data': {
                        'name': 'Local AI Podcast Studio Pro',
                        'description': 'Lifetime access: unlimited podcasts, 50k word limit, batch processing',
                    },
                    'unit_amount': 2900,  # $29.00
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=f"http://{settings.host}:{settings.port}/success",
            cancel_url=f"http://{settings.host}:{settings.port}/cancel",
        )
        return {"url": checkout_session.url}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/success", response_class=HTMLResponse)
async def success():
    """Payment success page."""
    return """
    <html>
    <head><title>Payment Success</title></head>
    <body style="font-family: sans-serif; text-align: center; padding: 50px;">
        <h1>✅ Payment Successful!</h1>
        <p>Thank you for upgrading to Pro. You now have unlimited access.</p>
        <p><a href="/">Return to Podcast Studio</a></p>
    </body>
    </html>
    """


@app.get("/cancel", response_class=HTMLResponse)
async def cancel():
    """Payment cancelled page."""
    return """
    <html>
    <head><title>Payment Cancelled</title></head>
    <body style="font-family: sans-serif; text-align: center; padding: 50px;">
        <h1>Payment Cancelled</h1>
        <p>No charges were made. You can try again anytime.</p>
        <p><a href="/">Return to Podcast Studio</a></p>
    </body>
    </html>
    """


@app.post("/webhook")
async def stripe_webhook(request: Request):
    """Handle Stripe webhook events."""
    if not settings.stripe_webhook_secret:
        raise HTTPException(status_code=501, detail="Webhooks not configured")
    
    payload = await request.body()
    sig_header = request.headers.get('stripe-signature')
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.stripe_webhook_secret
        )
        
        # Handle payment success
        if event['type'] == 'checkout.session.completed':
            session = event['data']['object']
            # TODO: Activate Pro features for customer
            print(f"Payment successful for session: {session['id']}")
        
        return {"status": "success"}
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
