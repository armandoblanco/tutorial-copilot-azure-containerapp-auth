#!/usr/bin/env python3
"""
Hello World Application - Simple Python HTTP Server with Entra ID Authentication
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import os
import json
import base64

class HelloWorldHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        
        # Get authenticated user information from EasyAuth headers
        user_name = self.headers.get('X-MS-CLIENT-PRINCIPAL-NAME', 'Guest')
        user_id = self.headers.get('X-MS-CLIENT-PRINCIPAL-ID', 'N/A')
        user_email = self.headers.get('X-MS-CLIENT-PRINCIPAL-NAME', 'N/A')
        
        # Decode full claims if available
        principal = self.headers.get('X-MS-CLIENT-PRINCIPAL', '')
        user_claims = {}
        if principal:
            try:
                decoded = base64.b64decode(principal).decode('utf-8')
                user_claims = json.loads(decoded)
                user_email = user_claims.get('claims', [{}])[0].get('val', user_email)
            except Exception as e:
                print(f"Error decoding principal: {e}")
        
        # Check if authenticated
        is_authenticated = user_id != 'N/A'
        
        html = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Azure Container Apps - Dashboard</title>
            <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
            <style>
                * {{
                    margin: 0;
                    padding: 0;
                    box-sizing: border-box;
                }}
                
                body {{
                    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
                    background: #f5f7fa;
                    min-height: 100vh;
                    display: flex;
                    flex-direction: column;
                }}
                
                /* Header */
                .header {{
                    background: linear-gradient(135deg, #0078d4 0%, #0063b1 100%);
                    color: white;
                    padding: 1.5rem 2rem;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                }}
                
                .header-content {{
                    max-width: 1200px;
                    margin: 0 auto;
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                }}
                
                .logo {{
                    display: flex;
                    align-items: center;
                    gap: 12px;
                    font-size: 1.25rem;
                    font-weight: 600;
                }}
                
                .logo svg {{
                    width: 32px;
                    height: 32px;
                }}
                
                .status-badge {{
                    background: rgba(255,255,255,0.2);
                    padding: 6px 16px;
                    border-radius: 20px;
                    font-size: 0.875rem;
                    font-weight: 500;
                    display: inline-flex;
                    align-items: center;
                    gap: 6px;
                }}
                
                .status-dot {{
                    width: 8px;
                    height: 8px;
                    background: #4ade80;
                    border-radius: 50%;
                    animation: pulse 2s infinite;
                }}
                
                @keyframes pulse {{
                    0%, 100% {{ opacity: 1; }}
                    50% {{ opacity: 0.5; }}
                }}
                
                /* Main Content */
                .main-content {{
                    flex: 1;
                    padding: 2rem;
                    max-width: 1200px;
                    margin: 0 auto;
                    width: 100%;
                }}
                
                .welcome-section {{
                    background: white;
                    border-radius: 16px;
                    padding: 2.5rem;
                    margin-bottom: 2rem;
                    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
                    border: 1px solid #e5e7eb;
                }}
                
                .welcome-title {{
                    font-size: 2rem;
                    font-weight: 700;
                    color: #1e293b;
                    margin-bottom: 0.5rem;
                }}
                
                .welcome-subtitle {{
                    color: #64748b;
                    font-size: 1rem;
                    margin-bottom: 1.5rem;
                }}
                
                .tech-stack {{
                    display: flex;
                    gap: 1rem;
                    flex-wrap: wrap;
                    margin-top: 1.5rem;
                }}
                
                .tech-badge {{
                    background: #f1f5f9;
                    padding: 8px 16px;
                    border-radius: 8px;
                    font-size: 0.875rem;
                    color: #475569;
                    font-weight: 500;
                    display: inline-flex;
                    align-items: center;
                    gap: 6px;
                }}
                
                /* User Info Cards */
                .cards-grid {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                    gap: 1.5rem;
                    margin-bottom: 2rem;
                }}
                
                .card {{
                    background: white;
                    border-radius: 12px;
                    padding: 1.5rem;
                    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
                    border: 1px solid #e5e7eb;
                    transition: transform 0.2s, box-shadow 0.2s;
                }}
                
                .card:hover {{
                    transform: translateY(-2px);
                    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
                }}
                
                .card-header {{
                    display: flex;
                    align-items: center;
                    gap: 12px;
                    margin-bottom: 1rem;
                    padding-bottom: 1rem;
                    border-bottom: 1px solid #f1f5f9;
                }}
                
                .card-icon {{
                    width: 40px;
                    height: 40px;
                    background: linear-gradient(135deg, #0078d4 0%, #0063b1 100%);
                    border-radius: 10px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    color: white;
                    font-size: 1.25rem;
                }}
                
                .card-title {{
                    font-weight: 600;
                    color: #1e293b;
                    font-size: 1rem;
                }}
                
                .card-content {{
                    color: #475569;
                    font-size: 0.875rem;
                    line-height: 1.6;
                }}
                
                .info-item {{
                    margin-bottom: 1rem;
                }}
                
                .info-label {{
                    font-size: 0.75rem;
                    text-transform: uppercase;
                    letter-spacing: 0.5px;
                    color: #94a3b8;
                    margin-bottom: 0.25rem;
                    font-weight: 600;
                }}
                
                .info-value {{
                    color: #1e293b;
                    font-weight: 500;
                    word-break: break-all;
                }}
                
                /* Actions */
                .actions {{
                    background: white;
                    border-radius: 12px;
                    padding: 1.5rem;
                    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
                    border: 1px solid #e5e7eb;
                    text-align: center;
                }}
                
                .logout-btn {{
                    background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%);
                    color: white;
                    padding: 12px 32px;
                    border-radius: 8px;
                    text-decoration: none;
                    font-weight: 600;
                    display: inline-flex;
                    align-items: center;
                    gap: 8px;
                    transition: transform 0.2s, box-shadow 0.2s;
                    border: none;
                    cursor: pointer;
                    font-size: 0.938rem;
                }}
                
                .logout-btn:hover {{
                    transform: translateY(-2px);
                    box-shadow: 0 4px 12px rgba(220, 38, 38, 0.3);
                }}
                
                /* Footer */
                .footer {{
                    background: white;
                    border-top: 1px solid #e5e7eb;
                    padding: 1.5rem 2rem;
                    text-align: center;
                    color: #64748b;
                    font-size: 0.875rem;
                }}
                
                /* Responsive */
                @media (max-width: 768px) {{
                    .header-content {{
                        flex-direction: column;
                        gap: 1rem;
                    }}
                    
                    .main-content {{
                        padding: 1rem;
                    }}
                    
                    .welcome-section {{
                        padding: 1.5rem;
                    }}
                    
                    .welcome-title {{
                        font-size: 1.5rem;
                    }}
                    
                    .cards-grid {{
                        grid-template-columns: 1fr;
                    }}
                }}
            </style>
        </head>
        <body>
            <!-- Header -->
            <header class="header">
                <div class="header-content">
                    <div class="logo">
                        <svg viewBox="0 0 24 24" fill="currentColor">
                            <path d="M12 2L2 7v10c0 5.55 3.84 10.74 9 12 5.16-1.26 9-6.45 9-12V7l-10-5z"/>
                        </svg>
                        <span>Azure Container Apps</span>
                    </div>
                    <div class="status-badge">
                        <span class="status-dot"></span>
                        Authenticated with Entra ID
                    </div>
                </div>
            </header>
            
            <!-- Main Content -->
            <main class="main-content">
                <div class="welcome-section">
                    <h1 class="welcome-title">Welcome, {user_name.split('@')[0] if is_authenticated else 'Guest'}</h1>
                    <p class="welcome-subtitle">You have successfully signed in to your Azure Container Apps application</p>
                    
                    <div class="tech-stack">
                        <span class="tech-badge">🐍 Python 3.11</span>
                        <span class="tech-badge">🐳 Docker</span>
                        <span class="tech-badge">☁️ Azure Container Apps</span>
                        <span class="tech-badge">🔐 Microsoft Entra ID</span>
                        <span class="tech-badge">🌐 HTTPS Enabled</span>
                    </div>
                </div>
                
                {f'''
                <div class="cards-grid">
                    <div class="card">
                        <div class="card-header">
                            <div class="card-icon">👤</div>
                            <h3 class="card-title">User Information</h3>
                        </div>
                        <div class="card-content">
                            <div class="info-item">
                                <div class="info-label">Username</div>
                                <div class="info-value">{user_name}</div>
                            </div>
                            <div class="info-item">
                                <div class="info-label">Email Address</div>
                                <div class="info-value">{user_email}</div>
                            </div>
                        </div>
                    </div>
                    
                    <div class="card">
                        <div class="card-header">
                            <div class="card-icon">🆔</div>
                            <h3 class="card-title">Identification</h3>
                        </div>
                        <div class="card-content">
                            <div class="info-item">
                                <div class="info-label">User ID</div>
                                <div class="info-value" style="font-size: 0.75rem;">{user_id}</div>
                            </div>
                            <div class="info-item">
                                <div class="info-label">Authentication Status</div>
                                <div class="info-value" style="color: #059669;">✓ Active</div>
                            </div>
                        </div>
                    </div>
                    
                    <div class="card">
                        <div class="card-header">
                            <div class="card-icon">🔒</div>
                            <h3 class="card-title">Authentication Provider</h3>
                        </div>
                        <div class="card-content">
                            <div class="info-item">
                                <div class="info-label">Provider</div>
                                <div class="info-value">Microsoft Entra ID</div>
                            </div>
                            <div class="info-item">
                                <div class="info-label">Method</div>
                                <div class="info-value">OAuth 2.0 / OpenID Connect</div>
                            </div>
                        </div>
                    </div>
                </div>
                
                <div class="actions">
                    <a href="/.auth/logout?post_logout_redirect_uri=/" class="logout-btn">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                            <path d="M17 7l-1.41 1.41L18.17 11H8v2h10.17l-2.58 2.58L17 17l5-5zM4 5h8V3H4c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h8v-2H4V5z"/>
                        </svg>
                        Sign Out
                    </a>
                </div>
                ''' if is_authenticated else '''
                <div class="card">
                    <div class="card-header">
                        <div class="card-icon">⚠️</div>
                        <h3 class="card-title">Not Authenticated</h3>
                    </div>
                    <div class="card-content">
                        <p>You must sign in to access this application.</p>
                    </div>
                </div>
                '''}  
            </main>
            
            <!-- Footer -->
            <footer class="footer">
                <p>© 2026 Azure Container Apps · Protected by Microsoft Entra ID · Running on Azure</p>
            </footer>
        </body>
        </html>
        """
        self.wfile.write(html.encode())
    
    def log_message(self, format, *args):
        print(f"[{self.address_string()}] {format % args}")

def main():
    port = int(os.environ.get('PORT', 8000))
    server_address = ('', port)
    httpd = HTTPServer(server_address, HelloWorldHandler)
    print(f"🚀 Server started on port {port}")
    print("✅ Ready to receive requests with Entra ID authentication...")
    httpd.serve_forever()

if __name__ == "__main__":
    main()
