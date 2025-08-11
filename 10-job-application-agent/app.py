import os
import json
import gradio as gr
from dotenv import load_dotenv
from datetime import datetime
import hashlib
import sqlite3
import shutil
import re
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
from langchain.memory import ConversationBufferMemory, FileChatMessageHistory
import base64
try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    from email.mime.text import MIMEText
    GMAIL_AVAILABLE = True
except ImportError:
    GMAIL_AVAILABLE = False
import pickle
import PyPDF2
from io import BytesIO

# Load environment variables
load_dotenv()

class JobApplicationAgent:
    def __init__(self):
        self.setup_database()
        self.setup_llm()
        self.setup_memory()
        self.setup_prompts()
        self.user_profile = self.load_user_profile()
        self.cv_content = self.load_cv_from_database()
        self.gmail_service = None
        
    def setup_database(self):
        """Initialize SQLite database for persistent storage"""
        self.db_path = "job_agent.db"
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create user profile table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_profile (
                id INTEGER PRIMARY KEY,
                name TEXT,
                email TEXT,
                phone TEXT,
                linkedin TEXT,
                portfolio TEXT,
                password_hash TEXT,
                created_at TIMESTAMP,
                updated_at TIMESTAMP
            )
        ''')
        
        # Create CV storage table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cv_storage (
                id INTEGER PRIMARY KEY,
                filename TEXT,
                content TEXT,
                uploaded_at TIMESTAMP,
                file_size INTEGER
            )
        ''')
        
        # Create conversation history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY,
                session_id TEXT,
                message_type TEXT,
                content TEXT,
                timestamp TIMESTAMP,
                metadata TEXT
            )
        ''')
        
        # Create application history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS application_history (
                id INTEGER PRIMARY KEY,
                company_name TEXT,
                job_title TEXT,
                job_description TEXT,
                contact_email TEXT,
                mode TEXT,
                generated_content TEXT,
                subject_line TEXT,
                sent_status TEXT,
                created_at TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_user_profile_db(self, profile):
        """Save user profile to database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check if profile exists
            cursor.execute("SELECT id FROM user_profile LIMIT 1")
            existing = cursor.fetchone()
            
            timestamp = datetime.now().isoformat()
            
            if existing:
                # Update existing profile
                cursor.execute('''
                    UPDATE user_profile SET 
                    name=?, email=?, phone=?, linkedin=?, portfolio=?, 
                    password_hash=?, updated_at=?
                    WHERE id=?
                ''', (profile['name'], profile['email'], profile['phone'], 
                     profile['linkedin'], profile['portfolio'], profile['password_hash'],
                     timestamp, existing[0]))
            else:
                # Insert new profile
                cursor.execute('''
                    INSERT INTO user_profile 
                    (name, email, phone, linkedin, portfolio, password_hash, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (profile['name'], profile['email'], profile['phone'], 
                     profile['linkedin'], profile['portfolio'], profile['password_hash'],
                     timestamp, timestamp))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Database error: {e}")
            return False
    
    def load_user_profile_db(self):
        """Load user profile from database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM user_profile ORDER BY updated_at DESC LIMIT 1")
            row = cursor.fetchone()
            
            if row:
                profile = {
                    "name": row[1] or "",
                    "email": row[2] or "",
                    "phone": row[3] or "",
                    "linkedin": row[4] or "",
                    "portfolio": row[5] or "",
                    "password_hash": row[6] or ""
                }
            else:
                profile = {
                    "name": "",
                    "email": "",
                    "phone": "",
                    "linkedin": "",
                    "portfolio": "",
                    "password_hash": ""
                }
            
            conn.close()
            return profile
        except Exception as e:
            print(f"Database error: {e}")
            return {
                "name": "",
                "email": "",
                "phone": "",
                "linkedin": "",
                "portfolio": "",
                "password_hash": ""
            }
    
    def save_cv_to_database(self, filename, content):
        """Save CV content to database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Delete old CV records (keep only latest)
            cursor.execute("DELETE FROM cv_storage")
            
            # Insert new CV
            cursor.execute('''
                INSERT INTO cv_storage (filename, content, uploaded_at, file_size)
                VALUES (?, ?, ?, ?)
            ''', (filename, content, datetime.now().isoformat(), len(content)))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Database error: {e}")
            return False
    
    def load_cv_from_database(self):
        """Load CV content from database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT content FROM cv_storage ORDER BY uploaded_at DESC LIMIT 1")
            row = cursor.fetchone()
            
            conn.close()
            return row[0] if row else ""
        except Exception as e:
            print(f"Database error: {e}")
            return ""
    
    def get_cv_info(self):
        """Get CV information from database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT filename, uploaded_at, file_size FROM cv_storage ORDER BY uploaded_at DESC LIMIT 1")
            row = cursor.fetchone()
            
            conn.close()
            if row:
                return f"📄 CV: {row[0]} (uploaded: {row[1][:19]}, size: {row[2]} chars)"
            else:
                return "No CV uploaded yet"
        except Exception as e:
            return "Error reading CV info"
    
    def save_application_history(self, company_name, job_title, job_description, contact_email, mode, generated_content, subject_line="", sent_status="Generated"):
        """Save application to history"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO application_history 
                (company_name, job_title, job_description, contact_email, mode, 
                 generated_content, subject_line, sent_status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (company_name, job_title, job_description[:500], contact_email, mode,
                 generated_content, subject_line, sent_status, datetime.now().isoformat()))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Database error: {e}")
            return False
    
    def get_application_history(self, limit=10):
        """Get recent application history"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT company_name, job_title, mode, sent_status, created_at 
                FROM application_history 
                ORDER BY created_at DESC 
                LIMIT ?
            ''', (limit,))
            
            rows = cursor.fetchall()
            conn.close()
            
            if rows:
                history = "📋 **Recent Applications:**\n\n"
                for row in rows:
                    history += f"• **{row[0]}** - {row[1]} ({row[2]}) - {row[3]} - {row[4][:19]}\n"
                return history
            else:
                return "No application history yet"
        except Exception as e:
            return "Error reading application history"
    
    def save_conversation_message(self, session_id, message_type, content, metadata=""):
        """Save conversation message to database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO conversations (session_id, message_type, content, timestamp, metadata)
                VALUES (?, ?, ?, ?, ?)
            ''', (session_id, message_type, content, datetime.now().isoformat(), metadata))
            
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Database error: {e}")
        
    def setup_llm(self):
        """Initialize the Gemini LLM"""
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment variables")
        
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=api_key,
            temperature=0.7,
            convert_system_message_to_human=True
        )
    
    def setup_memory(self):
        """Initialize conversation memory with file storage"""
        # Create memory directory if it doesn't exist
        os.makedirs("memory", exist_ok=True)
        
        # Use file-based message history for persistence
        self.message_history = FileChatMessageHistory("memory/chat_history.json")
        
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
            chat_memory=self.message_history
        )
    
    def setup_prompts(self):
        """Setup prompt templates for different output modes"""
        
        # Email Template
        self.email_prompt = PromptTemplate(
            input_variables=["name", "email", "phone", "linkedin", "portfolio", "cv_content", 
                           "company_name", "job_title", "job_description", "contact_email"],
            template="""You are a professional job application assistant. Create a compelling email for a job application.

Personal Information:
Name: {name}
Portfolio: {portfolio}
Email: {email}
Phone: {phone}
LinkedIn: {linkedin}

CV/Resume Content:
{cv_content}

Job Application Details:
Company: {company_name}
Position: {job_title}
Job Description: {job_description}
Contact Email: {contact_email}

Create a professional email that:
1. Has an engaging subject line
2. Introduces the candidate professionally
3. Highlights relevant experience from the CV that matches the job requirements
4. Shows enthusiasm for the company and role
5. Includes a call to action
6. Maintains professional tone
7. Mention bit of my projects also and experience that are relevant to the job

IMPORTANT FORMATTING RULES:
- Write in clean, readable paragraphs without excessive line breaks
- Keep each paragraph as continuous flowing text
- Separate paragraphs with only ONE blank line
- Do not break sentences across multiple lines unless necessary
- Maximum 3 paragraphs for the email body
- Keep it concise and professional
- DO NOT include signature/contact details in the body - these will be added automatically
- The greetings should be confirmed as "Dear Hiring Manager" or similar based on the job description
- DO NOT EVER ADD GENERATED EMAIL TO THE SUBJECT LINE

Format your response as:
SUBJECT: [Email subject line]

BODY:
[Write the email body as 3 well-structured paragraphs with proper paragraph spacing. Each paragraph should be written as continuous text without unnecessary line breaks. Do not include signature or contact information as this will be added automatically.]

Make it personal, engaging, and tailored to the specific job and company. Limit to MAX 300 words for the body content."""
        )
        
        # Cover Letter Template
        self.cover_letter_prompt = PromptTemplate(
            input_variables=["name", "email", "phone", "linkedin", "portfolio", "cv_content", 
                           "company_name", "job_title", "job_description"],
            template="""You are a professional job application assistant. Create a compelling cover letter.

Personal Information:
Name: {name}
Email: {email}
Phone: {phone}
LinkedIn: {linkedin}
Portfolio: {portfolio}

CV/Resume Content:
{cv_content}

Job Application Details:
Company: {company_name}
Position: {job_title}
Job Description: {job_description}

Create a professional cover letter that:
1. Has proper business letter format
2. Strong opening paragraph that grabs attention
3. Body paragraphs highlighting relevant experience and achievements
4. Shows knowledge of the company and role
5. Professional closing with call to action
6. Formal business letter structure

Make it compelling, specific to the role, and showcase the candidates best qualifications. Ensure there is only max 3 paragraphs, concise, and to the point. Try to limit to MAX 200 to 300 words."""
        )
        
        # Short Message Template
        self.message_prompt = PromptTemplate(
            input_variables=["name", "linkedin", "portfolio", "cv_content", 
                           "company_name", "job_title", "job_description"],
            template="""You are a professional networking assistant. Create a short, engaging message for LinkedIn or brief email.

Personal Information:
Name: {name}
LinkedIn: {linkedin}
Portfolio: {portfolio}

CV/Resume Content:
{cv_content}

Job Application Details:
Company: {company_name}
Position: {job_title}
Job Description: {job_description}

Create a concise, professional message (2-3 sentences) that:
1. Introduces the candidate briefly
2. Mentions the specific role interest
3. Highlights 1-2 key qualifications
4. Includes a call to action

Keep it under 150 words, engaging, and professional."""
        )
    
    def load_user_profile(self):
        """Load user profile from database"""
        return self.load_user_profile_db()
    
    def save_user_profile(self, profile):
        """Save user profile to database"""
        return self.save_user_profile_db(profile)
    
    def hash_password(self, password):
        """Hash password for simple authentication"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def authenticate_user(self, password):
        """Simple password authentication"""
        if not self.user_profile.get("password_hash"):
            return False
        return self.hash_password(password) == self.user_profile["password_hash"]
    
    def setup_user_account(self, name, email, phone, linkedin, portfolio, password):
        """Setup initial user account"""
        profile = {
            "name": name,
            "email": email,
            "phone": phone,
            "linkedin": linkedin,
            "portfolio": portfolio,
            "password_hash": self.hash_password(password)
        }
        
        if self.save_user_profile(profile):
            self.user_profile = profile
            return True, "✅ Account setup successful!"
        else:
            return False, "❌ Failed to save account"
    
    def update_user_profile(self, name, email, phone, linkedin, portfolio):
        """Update user profile (keeping password unchanged)"""
        self.user_profile.update({
            "name": name,
            "email": email,
            "phone": phone,
            "linkedin": linkedin,
            "portfolio": portfolio
        })
        
        if self.save_user_profile(self.user_profile):
            return "✅ Profile updated successfully!"
        else:
            return "❌ Failed to update profile"
    
    def load_cv_from_pdf(self, pdf_file):
        """Extract text from uploaded PDF CV and save to database"""
        try:
            if pdf_file is None:
                return "No file uploaded", ""
            
            # Read PDF content
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            text_content = ""
            
            for page in pdf_reader.pages:
                text_content += page.extract_text() + "\n"
            
            if text_content.strip():
                # Save to database
                filename = pdf_file.name if hasattr(pdf_file, 'name') else "uploaded_cv.pdf"
                if self.save_cv_to_database(filename, text_content):
                    self.cv_content = text_content
                    return f"✅ CV loaded and saved successfully! ({len(text_content)} characters)", text_content[:500] + "..."
                else:
                    return "❌ Failed to save CV to database", ""
            else:
                return "❌ Could not extract text from PDF", ""
                
        except Exception as e:
            return f"❌ Error loading PDF: {str(e)}", ""
    
    def setup_gmail_credentials(self):
        """Setup Gmail API credentials"""
        try:
            if not GMAIL_AVAILABLE:
                return "❌ Gmail API libraries not available. Install: pip install google-api-python-client google-auth google-auth-oauthlib"
            
            # Updated scopes - include both send and readonly for profile
            SCOPES = [
                'https://www.googleapis.com/auth/gmail.send',
                'https://www.googleapis.com/auth/gmail.readonly'
            ]
            creds = None
            
            # Get the directory where the app is running
            app_dir = os.path.dirname(os.path.abspath(__file__))
            credentials_path = os.path.join(app_dir, 'credentials.json')
            token_path = os.path.join(app_dir, 'token.pickle')
            
            # Debug information
            debug_info = f"App directory: {app_dir}\nCredentials path: {credentials_path}\nFile exists: {os.path.exists(credentials_path)}\n"
            
            # Load existing credentials
            if os.path.exists(token_path):
                try:
                    with open(token_path, 'rb') as token:
                        creds = pickle.load(token)
                    debug_info += "Token loaded from pickle file\n"
                    
                    # Check if token has the required scopes
                    if creds and hasattr(creds, 'scopes'):
                        current_scopes = set(creds.scopes) if creds.scopes else set()
                        required_scopes = set(SCOPES)
                        if not required_scopes.issubset(current_scopes):
                            debug_info += f"Token has insufficient scopes. Current: {current_scopes}, Required: {required_scopes}\n"
                            debug_info += "Removing old token to request new scopes\n"
                            os.remove(token_path)
                            creds = None
                    
                except Exception as e:
                    debug_info += f"Error loading token: {e}\n"
                    creds = None
            
            # If no valid credentials, get new ones
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    try:
                        creds.refresh(Request())
                        debug_info += "Token refreshed successfully\n"
                    except Exception as e:
                        # If refresh fails, remove old token and re-authenticate
                        debug_info += f"Token refresh failed: {e}\n"
                        if os.path.exists(token_path):
                            os.remove(token_path)
                        creds = None
                
                if not creds:
                    if not os.path.exists(credentials_path):
                        return f"❌ credentials.json file not found.\n{debug_info}\nPlease ensure credentials.json is in the same directory as app.py"
                    
                    try:
                        # Try to load and check the credentials file
                        with open(credentials_path, 'r') as f:
                            cred_data = json.load(f)
                        
                        debug_info += f"Credentials file loaded successfully\n"
                        debug_info += f"Credential type: {'installed' if 'installed' in cred_data else 'web' if 'web' in cred_data else 'unknown'}\n"
                        
                        # Check if it's a web application credential (needs conversion)
                        if 'web' in cred_data:
                            # Convert web credentials to desktop format
                            web_creds = cred_data['web']
                            desktop_creds = {
                                "installed": {
                                    "client_id": web_creds['client_id'],
                                    "project_id": web_creds['project_id'],
                                    "auth_uri": web_creds['auth_uri'],
                                    "token_uri": web_creds['token_uri'],
                                    "auth_provider_x509_cert_url": web_creds['auth_provider_x509_cert_url'],
                                    "client_secret": web_creds['client_secret'],
                                    "redirect_uris": ["http://localhost"]
                                }
                            }
                            
                            # Save the converted credentials
                            desktop_path = os.path.join(app_dir, 'credentials_desktop.json')
                            with open(desktop_path, 'w') as f:
                                json.dump(desktop_creds, f, indent=2)
                            
                            credentials_file = desktop_path
                            message_addendum = "\n(Converted web credentials to desktop format)"
                        else:
                            credentials_file = credentials_path
                            message_addendum = ""
                        
                        debug_info += f"Using credentials file: {credentials_file}\n"
                        debug_info += f"Requesting scopes: {SCOPES}\n"
                        
                        # Create the OAuth flow
                        flow = InstalledAppFlow.from_client_secrets_file(credentials_file, SCOPES)
                        
                        # Run the OAuth flow
                        debug_info += "Starting OAuth flow...\n"
                        creds = flow.run_local_server(
                            port=0,
                            access_type='offline',
                            prompt='consent'  # Force consent to ensure all scopes are granted
                        )
                        debug_info += "OAuth flow completed successfully\n"
                        debug_info += f"Granted scopes: {creds.scopes}\n"
                        
                    except json.JSONDecodeError as e:
                        return f"❌ Invalid credentials.json file format: {e}\n{debug_info}\nPlease download a new one from Google Cloud Console."
                    except Exception as e:
                        return f"❌ OAuth flow error: {str(e)}\n{debug_info}\n\nTry these steps:\n1. Make sure your credentials are for a 'Desktop Application'\n2. Enable Gmail API in Google Cloud Console\n3. Add your email to test users if in testing mode\n4. If still failing, try deleting token.pickle and re-authenticating"
                
                # Save credentials for next run
                try:
                    with open(token_path, 'wb') as token:
                        pickle.dump(creds, token)
                    debug_info += "Token saved successfully\n"
                except Exception as e:
                    return f"❌ Could not save token: {str(e)}\n{debug_info}"
            
            # Test the credentials by building the service
            try:
                self.gmail_service = build('gmail', 'v1', credentials=creds)
                
                # Try a simpler test first - just get labels instead of profile
                try:
                    labels = self.gmail_service.users().labels().list(userId='me').execute()
                    debug_info += "Gmail API labels test successful\n"
                    
                    # Now try to get profile
                    try:
                        profile = self.gmail_service.users().getProfile(userId='me').execute()
                        email_address = profile.get('emailAddress', 'unknown')
                        debug_info += f"Gmail API profile test successful. Email: {email_address}\n"
                    except Exception as profile_error:
                        # Profile might not be accessible, but we can still send emails
                        debug_info += f"Profile access failed (this is OK): {profile_error}\n"
                        email_address = "Email sending available (profile access limited)"
                    
                    return f"✅ Gmail API connected successfully!\nEmail: {email_address}{message_addendum if 'message_addendum' in locals() else ''}\n\n{debug_info}"
                    
                except Exception as api_error:
                    return f"❌ Gmail API test failed: {str(api_error)}\n{debug_info}\n\nThe credentials work but there might be API restrictions.\nEmail sending should still work if you have the send scope."
                    
            except Exception as e:
                return f"❌ Gmail service creation failed: {str(e)}\n{debug_info}\n\nThis might be because:\n1. Gmail API is not enabled\n2. Your email is not added to test users\n3. App is in testing mode but not published"
            
        except Exception as e:
            return f"❌ Gmail setup error: {str(e)}\n\nWorking directory: {os.getcwd()}\nApp file location: {os.path.abspath(__file__)}"
    
    def clean_email_text(self, text):
        """Clean up text formatting for better email readability"""
        import re
        
        # Split into lines and process
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            # Remove extra whitespace
            line = line.strip()
            
            # Skip empty lines, but preserve intentional paragraph breaks
            if line:
                cleaned_lines.append(line)
            else:
                # Only add empty line if the last line wasn't empty (preserve paragraph structure)
                if cleaned_lines and cleaned_lines[-1] != '':
                    cleaned_lines.append('')
        
        # Join lines back together
        cleaned_text = '\n'.join(cleaned_lines)
        
        # Remove excessive consecutive newlines (more than 2)
        cleaned_text = re.sub(r'\n{3,}', '\n\n', cleaned_text)
        
        # Ensure proper paragraph formatting - join lines that should be together
        paragraphs = cleaned_text.split('\n\n')
        formatted_paragraphs = []
        
        for paragraph in paragraphs:
            if paragraph.strip():
                # Join lines within paragraph that aren't special formatting
                lines_in_para = paragraph.split('\n')
                formatted_lines = []
                
                for line in lines_in_para:
                    line = line.strip()
                    if line:
                        # Check if this is a special line (starts with number, bullet, etc.)
                        if re.match(r'^(\d+\.|•|\*|-|\w+:)', line) or line.startswith('SUBJECT:') or line.startswith('BODY:'):
                            formatted_lines.append(line)
                        else:
                            # Regular paragraph text - join with previous if it exists and isn't special
                            if (formatted_lines and 
                                not re.match(r'^(\d+\.|•|\*|-|\w+:)', formatted_lines[-1]) and
                                not formatted_lines[-1].startswith('SUBJECT:') and 
                                not formatted_lines[-1].startswith('BODY:')):
                                # Join with previous line with a space
                                formatted_lines[-1] += ' ' + line
                            else:
                                formatted_lines.append(line)
                
                formatted_paragraphs.append('\n'.join(formatted_lines))
        
        return '\n\n'.join(formatted_paragraphs)

    def send_email_via_gmail(self, to_email, subject, body):
        """Send email using Gmail API and update history"""
        try:
            if not GMAIL_AVAILABLE:
                return "❌ Gmail API libraries not available. Please install google-api-python-client"
            
            if not self.gmail_service:
                return "❌ Gmail not configured. Please setup Gmail first."
            
            # Clean up the email body formatting
            cleaned_body = self.clean_email_text(body)
            
            # Get sender email for proper formatting
            try:
                profile = self.gmail_service.users().getProfile(userId='me').execute()
                from_email = profile.get('emailAddress', 'me')
            except Exception:
                # If profile access fails, use 'me' as sender
                from_email = 'me'
            
            # Create message using proper MIME format
            message = MIMEText(cleaned_body)
            message['to'] = to_email
            message['subject'] = subject
            message['from'] = from_email
            
            # Encode the message properly
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
            
            # Send the email
            send_message = self.gmail_service.users().messages().send(
                userId="me", 
                body={'raw': raw_message}
            ).execute()
            
            # Update database with sent status
            try:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE application_history 
                    SET sent_status = 'Sent via Gmail', created_at = ?
                    WHERE subject_line = ? 
                    ORDER BY created_at DESC 
                    LIMIT 1
                ''', (datetime.now().isoformat(), subject))
                conn.commit()
                conn.close()
            except:
                pass  # Don't fail email sending if database update fails
            
            return f"✅ Email sent successfully! Message ID: {send_message['id']}"
            
        except Exception as e:
            return f"❌ Failed to send email: {str(e)}"
    
    def generate_content(self, mode, company_name, job_title, job_description, contact_email=""):
        """Generate job application content based on mode"""
        try:
            if not self.cv_content:
                return "❌ Please upload your CV first", ""
            
            if not all([company_name, job_title, job_description]):
                return "❌ Please fill in all required fields", ""
            
            # Save conversation context
            session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            self.save_conversation_message(session_id, "user_input", 
                f"Generate {mode} for {company_name} - {job_title}")
            
            # Prepare input variables
            inputs = {
                "name": self.user_profile["name"],
                "email": self.user_profile["email"],
                "phone": self.user_profile["phone"],
                "linkedin": self.user_profile["linkedin"],
                "portfolio": self.user_profile["portfolio"],
                "cv_content": self.cv_content[:2000],  # Limit CV content to avoid token limits
                "company_name": company_name,
                "job_title": job_title,
                "job_description": job_description
            }
            
            if mode == "Email":
                inputs["contact_email"] = contact_email
                try:
                    # Use the prompt directly with the LLM
                    formatted_prompt = self.email_prompt.format(**inputs)
                    result = self.llm.invoke(formatted_prompt).content
                except Exception as e:
                    # Fallback to chain method
                    chain = self.email_prompt | self.llm
                    result = chain.invoke(inputs).content
                
                # Parse email parts - improved parsing logic
                print(f"🔍 Debug - AI Response:\n{result[:200]}...")  # Debug the AI response
                
                if "SUBJECT:" in result and "BODY:" in result:
                    try:
                        parts = result.split("BODY:", 1)
                        subject = parts[0].replace("SUBJECT:", "").strip()
                        body = parts[1].strip()
                        
                        print(f"🔍 Debug - Parsed Subject: {subject}")
                        print(f"🔍 Debug - Body Preview: {body[:100]}...")
                        
                        # Add professional email signature/footer
                        email_footer = f"\n\nBest regards,\n{self.user_profile['name']}\n{self.user_profile['email']}"
                        if self.user_profile.get('phone'):
                            email_footer += f"\n{self.user_profile['phone']}"
                        if self.user_profile.get('linkedin'):
                            email_footer += f"\nLinkedIn: {self.user_profile['linkedin']}"
                        if self.user_profile.get('portfolio'):
                            email_footer += f"\nPortfolio: {self.user_profile['portfolio']}"
                        
                        body_with_footer = body + email_footer
                        
                        # Save to history
                        self.save_application_history(company_name, job_title, job_description, 
                                                    contact_email, mode, body_with_footer, subject)
                        self.save_conversation_message(session_id, "ai_response", result)
                        
                        return subject, body_with_footer  # Return just subject without "Subject:" prefix
                    except Exception as parse_error:
                        print(f"🔍 Debug - Parsing error: {parse_error}")
                        # Fall through to fallback case
                
                # Fallback case - try to extract subject from the beginning if it exists
                lines = result.strip().split('\n')
                potential_subject = ""
                email_content = result
                
                # Look for subject line in first few lines
                for i, line in enumerate(lines[:5]):
                    line_clean = line.strip()
                    if line_clean.lower().startswith(('subject:', 'application', 'job application', 'position')):
                        if line_clean.lower().startswith('subject:'):
                            potential_subject = line_clean.replace('subject:', '').replace('SUBJECT:', '').strip()
                            # Remove this line from content
                            email_content = '\n'.join(lines[i+1:]).strip()
                        elif line_clean and len(line_clean) > 10:  # Likely a subject line
                            potential_subject = line_clean
                            # Remove this line from content
                            email_content = '\n'.join(lines[i+1:]).strip()
                        break
                
                if not potential_subject:
                    potential_subject = f"Application for {job_title} - {self.user_profile['name']}"
                
                print(f"🔍 Debug - Fallback Subject: {potential_subject}")
                print(f"🔍 Debug - Fallback Content Preview: {email_content[:100]}...")
                
                # Add footer to content
                email_footer = f"\n\nBest regards,\n{self.user_profile['name']}\n{self.user_profile['email']}"
                if self.user_profile.get('phone'):
                    email_footer += f"\n{self.user_profile['phone']}"
                if self.user_profile.get('linkedin'):
                    email_footer += f"\nLinkedIn: {self.user_profile['linkedin']}"
                if self.user_profile.get('portfolio'):
                    email_footer += f"\nPortfolio: {self.user_profile['portfolio']}"
                
                content_with_footer = email_content + email_footer
                
                # Save to history
                self.save_application_history(company_name, job_title, job_description, 
                                            contact_email, mode, content_with_footer, potential_subject)
                self.save_conversation_message(session_id, "ai_response", result)
                return potential_subject, content_with_footer
                    
            elif mode == "Cover Letter":
                try:
                    # Use the prompt directly with the LLM
                    formatted_prompt = self.cover_letter_prompt.format(**inputs)
                    result = self.llm.invoke(formatted_prompt).content
                except Exception as e:
                    # Fallback to chain method
                    chain = self.cover_letter_prompt | self.llm
                    result = chain.invoke(inputs).content
                
                # Save to history
                self.save_application_history(company_name, job_title, job_description, 
                                            contact_email, mode, result)
                self.save_conversation_message(session_id, "ai_response", result)
                
                return "Cover Letter Generated", result
                
            elif mode == "Short Message":
                try:
                    # Use the prompt directly with the LLM
                    formatted_prompt = self.message_prompt.format(**inputs)
                    result = self.llm.invoke(formatted_prompt).content
                except Exception as e:
                    # Fallback to chain method
                    chain = self.message_prompt | self.llm
                    result = chain.invoke(inputs).content
                
                # Save to history
                self.save_application_history(company_name, job_title, job_description, 
                                            contact_email, mode, result)
                self.save_conversation_message(session_id, "ai_response", result)
                
                return "Short Message Generated", result
            
        except Exception as e:
            return f"❌ Error generating content: {str(e)}", ""
    
    def create_interface(self):
        """Create Gradio interface"""
        
        def check_auth(password):
            if self.authenticate_user(password):
                # Create session token and save to file
                import uuid
                session_token = str(uuid.uuid4())
                try:
                    with open("session.txt", "w") as f:
                        f.write(session_token)
                except:
                    pass
                return gr.update(visible=False), gr.update(visible=True), "✅ Login successful!"
            else:
                return gr.update(visible=True), gr.update(visible=False), "❌ Invalid password"
        
        def check_setup_needed():
            return not bool(self.user_profile.get("password_hash"))
        
        def handle_setup(name, email, phone, linkedin, portfolio, password, confirm_password):
            if password != confirm_password:
                return gr.update(visible=True), gr.update(visible=False), gr.update(visible=False), "❌ Passwords don't match"
            
            if len(password) < 6:
                return gr.update(visible=True), gr.update(visible=False), gr.update(visible=False), "❌ Password must be at least 6 characters"
            
            success, message = self.setup_user_account(name, email, phone, linkedin, portfolio, password)
            if success:
                # Create session token after successful setup
                import uuid
                session_token = str(uuid.uuid4())
                try:
                    with open("session.txt", "w") as f:
                        f.write(session_token)
                except:
                    pass
                return gr.update(visible=False), gr.update(visible=False), gr.update(visible=True), message
            else:
                return gr.update(visible=True), gr.update(visible=False), gr.update(visible=False), message
        
        def logout_user():
            """Logout user by removing session"""
            try:
                if os.path.exists("session.txt"):
                    os.remove("session.txt")
                return gr.update(visible=False), gr.update(visible=True), "Logged out successfully!"
            except:
                return gr.update(visible=False), gr.update(visible=True), "Logged out!"
        
        def check_session_on_load():
            """Check if there's a valid session when page loads"""
            try:
                if os.path.exists("session.txt") and self.user_profile.get("password_hash"):
                    # User is set up and has session, show main app
                    return gr.update(visible=False), gr.update(visible=False), gr.update(visible=True)
                elif self.user_profile.get("password_hash"):
                    # User is set up but no session, show login
                    return gr.update(visible=False), gr.update(visible=True), gr.update(visible=False)
                else:
                    # No user setup, show setup
                    return gr.update(visible=True), gr.update(visible=False), gr.update(visible=False)
            except:
                # Default to setup if any error
                return gr.update(visible=True), gr.update(visible=False), gr.update(visible=False)
        
        with gr.Blocks(title="Job Application Email Agent", theme=gr.themes.Soft()) as interface:
            gr.Markdown("# 📧💼 Job Application Email Agent")
            gr.Markdown("**Smart assistant for creating personalized job applications**")
            
            # Determine initial visibility based on session and user setup status
            session_exists = os.path.exists("session.txt")
            user_exists = bool(self.user_profile.get("password_hash"))
            
            # Show main app if session exists and user is set up
            show_main = session_exists and user_exists
            # Show login if user exists but no session
            show_login = user_exists and not session_exists
            # Show setup if no user
            show_setup = not user_exists
            
            # Authentication/Setup Section
            with gr.Column(visible=show_setup) as setup_section:
                gr.Markdown("## 🔧 Initial Setup")
                gr.Markdown("Please set up your account and personal information:")
                
                with gr.Row():
                    setup_name = gr.Textbox(label="Full Name", placeholder="Your full name")
                    setup_email = gr.Textbox(label="Email Address", placeholder="your.email@example.com")
                
                with gr.Row():
                    setup_phone = gr.Textbox(label="Phone Number", placeholder="+1234567890")
                    setup_linkedin = gr.Textbox(label="LinkedIn URL", placeholder="https://linkedin.com/in/yourprofile")
                
                setup_portfolio = gr.Textbox(label="Portfolio URL", placeholder="https://yourportfolio.com")
                
                with gr.Row():
                    setup_password = gr.Textbox(label="Password", type="password", placeholder="Enter a secure password")
                    setup_confirm = gr.Textbox(label="Confirm Password", type="password", placeholder="Confirm your password")
                
                setup_btn = gr.Button("Create Account", variant="primary")
                setup_status = gr.Textbox(label="Status", interactive=False)
            
            with gr.Column(visible=show_login) as login_section:
                gr.Markdown("## 🔐 Login")
                gr.Markdown("Welcome back! Please enter your password to continue.")
                password_input = gr.Textbox(label="Password", type="password", placeholder="Enter your password")
                login_btn = gr.Button("Login", variant="primary")
                login_status = gr.Textbox(label="Status", interactive=False)
            
            # Main Application
            with gr.Column(visible=show_main) as main_app:
                # Profile Management
                with gr.Accordion("👤 Profile Settings", open=False):
                    gr.Markdown("Update your personal information:")
                    
                    with gr.Row():
                        profile_name = gr.Textbox(label="Full Name", value=self.user_profile.get("name", ""))
                        profile_email = gr.Textbox(label="Email", value=self.user_profile.get("email", ""))
                    
                    with gr.Row():
                        profile_phone = gr.Textbox(label="Phone", value=self.user_profile.get("phone", ""))
                        profile_linkedin = gr.Textbox(label="LinkedIn", value=self.user_profile.get("linkedin", ""))
                    
                    profile_portfolio = gr.Textbox(label="Portfolio", value=self.user_profile.get("portfolio", ""))
                    
                    with gr.Row():
                        update_profile_btn = gr.Button("Update Profile")
                        logout_btn = gr.Button("Logout", variant="stop")
                    
                    profile_status = gr.Textbox(label="Status", interactive=False)
                
                # CV Upload Section
                with gr.Accordion("📄 CV Management", open=True):
                    with gr.Row():
                        with gr.Column():
                            cv_upload = gr.File(label="Upload CV (PDF)", file_types=[".pdf"])
                            cv_status = gr.Textbox(label="CV Status", interactive=False)
                        with gr.Column():
                            cv_info = gr.Textbox(label="Current CV Info", value=self.get_cv_info(), interactive=False)
                            refresh_cv_btn = gr.Button("Refresh CV Info")
                    
                    cv_preview = gr.Textbox(label="CV Preview", lines=5, interactive=False)
                
                # Application History Section
                with gr.Accordion("📋 Application History", open=False):
                    history_display = gr.Textbox(
                        label="Recent Applications", 
                        value=self.get_application_history(),
                        lines=8,
                        interactive=False
                    )
                    refresh_history_btn = gr.Button("Refresh History")
                
                # Gmail Setup
                with gr.Accordion("📧 Gmail Setup", open=False):
                    gr.Markdown("**Setup Instructions:**")
                    gr.Markdown("""
                    **Option 1: Quick Setup (Recommended)**
                    - You already have credentials.json file
                    - Click 'Setup Gmail API' below
                    - Complete OAuth flow in browser
                    - App will automatically convert web credentials to desktop format
                    
                    **Option 2: Create New Desktop Credentials**
                    1. Go to [Google Cloud Console](https://console.cloud.google.com/)
                    2. Select your project: `mycustomscheduler`
                    3. Go to APIs & Services > Credentials
                    4. Click 'Create Credentials' > 'OAuth 2.0 Client ID'
                    5. Choose 'Desktop Application' (not Web!)
                    6. Download as credentials.json
                    7. Replace your current credentials.json
                    
                    **Troubleshooting:**
                    - If you get 'access_denied', add your email to test users
                    - If you get API errors, ensure Gmail API is enabled
                    - If app is in testing mode, publish it or add test users
                    """)
                    
                    setup_gmail_btn = gr.Button("Setup Gmail API", variant="primary")
                    gmail_status = gr.Textbox(label="Gmail Status", lines=6, interactive=False)
                
                # Job Application Section
                gr.Markdown("## 💼 Create Job Application")
                
                with gr.Row():
                    with gr.Column():
                        company_name = gr.Textbox(label="Company Name", placeholder="e.g., Google")
                        job_title = gr.Textbox(label="Job Title", placeholder="e.g., Software Engineer")
                        contact_email = gr.Textbox(label="Contact Email (for sending)", placeholder="hr@company.com")
                    
                    with gr.Column():
                        mode_dropdown = gr.Dropdown(
                            choices=["Email", "Cover Letter", "Short Message"],
                            label="Output Mode",
                            value="Email"
                        )
                
                job_description = gr.Textbox(
                    label="Job Description",
                    placeholder="Paste the job description here...",
                    lines=8
                )
                
                generate_btn = gr.Button("Generate Application", variant="primary")
                
                # Output Section
                with gr.Row():
                    with gr.Column():
                        output_title = gr.Textbox(label="Title/Subject", interactive=False)
                        output_content = gr.Textbox(label="Generated Content", lines=15, interactive=False)
                    
                    with gr.Column():
                        gr.Markdown("### 📤 Actions")
                        
                        # Email confirmation and sending
                        with gr.Group():
                            gr.Markdown("**Email Confirmation:**")
                            confirm_send = gr.Checkbox(label="I confirm this email is ready to send")
                            send_email_btn = gr.Button("Send Email via Gmail", variant="secondary")
                            send_status = gr.Textbox(label="Send Status", interactive=False)
                        
                        # Copy options
                        gr.Markdown("**Copy Options:**")
                        copy_subject_btn = gr.Button("Copy Subject")
                        copy_content_btn = gr.Button("Copy Content")
            
            # Event Handlers
            setup_btn.click(
                fn=handle_setup,
                inputs=[setup_name, setup_email, setup_phone, setup_linkedin, setup_portfolio, setup_password, setup_confirm],
                outputs=[setup_section, login_section, main_app, setup_status]
            )
            
            login_btn.click(
                fn=check_auth,
                inputs=[password_input],
                outputs=[login_section, main_app, login_status]
            )
            
            update_profile_btn.click(
                fn=self.update_user_profile,
                inputs=[profile_name, profile_email, profile_phone, profile_linkedin, profile_portfolio],
                outputs=[profile_status]
            )
            
            logout_btn.click(
                fn=logout_user,
                outputs=[main_app, login_section, profile_status]
            )
            
            cv_upload.upload(
                fn=self.load_cv_from_pdf,
                inputs=[cv_upload],
                outputs=[cv_status, cv_preview]
            )
            
            refresh_cv_btn.click(
                fn=self.get_cv_info,
                outputs=[cv_info]
            )
            
            refresh_history_btn.click(
                fn=self.get_application_history,
                outputs=[history_display]
            )
            
            setup_gmail_btn.click(
                fn=self.setup_gmail_credentials,
                outputs=[gmail_status]
            )
            
            generate_btn.click(
                fn=self.generate_content,
                inputs=[mode_dropdown, company_name, job_title, job_description, contact_email],
                outputs=[output_title, output_content]
            )
            
            def send_email_handler(confirm, to_email, subject, content):
                if not confirm:
                    return "❌ Please confirm before sending"
                if not to_email:
                    return "❌ Contact email is required"
                return self.send_email_via_gmail(to_email, subject, content)
            
            send_email_btn.click(
                fn=send_email_handler,
                inputs=[confirm_send, contact_email, output_title, output_content],
                outputs=[send_status]
            )
        
        return interface

def main():
    """Main function to run the app"""
    try:
        app = JobApplicationAgent()
        interface = app.create_interface()
        
        print("🚀 Starting Job Application Email Agent...")
        print("📝 Features:")
        print("   ✅ Secure login system")
        print("   ✅ CV upload and processing")
        print("   ✅ Email, Cover Letter, and Message generation")
        print("   ✅ Gmail API integration")
        print("   ✅ Profile management")
        print("\n🌐 Open your browser to start using the agent")
        
        interface.launch(
            server_name="127.0.0.1",
            server_port=7868,
            share=False,
            debug=True
        )
    
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        print("💡 Make sure to set your GOOGLE_API_KEY in the .env file")

if __name__ == "__main__":
    main()
