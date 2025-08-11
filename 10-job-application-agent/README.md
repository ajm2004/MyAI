# 📧💼 Job Application Email Agent

A smart AI assistant that creates personalized job applications using your CV and generates professional emails, cover letters, and short messages.

## 🌟 Features

- **Secure Login System**: Password-protected access to your personal data
- **CV Integration**: Upload and process your PDF CV for context
- **Multi-Mode Generation**: Create emails, cover letters, or short messages
- **Gmail Integration**: Send emails directly through Gmail API
- **Profile Management**: Store and update personal information
- **Email Confirmation**: Review emails before sending
- **Memory**: Remembers your preferences across sessions

## 🚀 Quick Start

### 1. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 2. Setup Environment
Your `.env` file already contains the Google API key. No changes needed.

### 3. Gmail API Setup (Optional - for sending emails)

#### Step-by-step Gmail Setup:

1. **Go to Google Cloud Console**
   - Visit: https://console.cloud.google.com/

2. **Create/Select Project**
   - Create a new project or select an existing one

3. **Enable Gmail API**
   - Go to "APIs & Services" > "Library"
   - Search for "Gmail API" and enable it

4. **Create Credentials**
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth 2.0 Client ID"
   - Choose "Desktop Application"
   - Download the credentials file

5. **Setup Credentials File**
   - Rename the downloaded file to `credentials.json`
   - Place it in the `10-job-application-agent` folder

6. **First-time Authorization**
   - Run the app and click "Setup Gmail API"
   - Complete the OAuth flow in your browser
   - Grant permissions to send emails

### 4. Run the Application
```powershell
python app.py
```

The app will open at: http://127.0.0.1:7868

## 💡 How to Use

### Initial Setup
1. **First Run**: Create your account with personal details
2. **Upload CV**: Upload your PDF CV for personalized content
3. **Setup Gmail** (optional): For sending emails directly

### Creating Applications
1. **Enter Job Details**: Company name, job title, job description
2. **Choose Mode**: Email, Cover Letter, or Short Message
3. **Generate**: Click "Generate Application"
4. **Review**: Check the generated content
5. **Send** (for emails): Confirm and send via Gmail

### Profile Management
- Update your contact information anytime
- Re-upload your CV when it changes
- All data is stored locally and securely

## 📁 File Structure

```
10-job-application-agent/
├── app.py                 # Main application
├── requirements.txt       # Python dependencies
├── .env                  # Environment variables
├── README.md             # This file
├── credentials.json      # Gmail credentials (after setup)
├── token.pickle          # Gmail token (auto-generated)
└── user_profile.json     # Your profile data (auto-generated)
```

## 🔧 Technical Details

### LangChain Components Used
- **ChatGoogleGenerativeAI**: Gemini 2.5 Flash for content generation
- **PromptTemplate**: Structured templates for different output modes
- **LLMChain**: Chain prompts with LLM for content generation
- **ConversationBufferMemory**: Remember conversation context

### Security Features
- Password hashing for account protection
- Local data storage (no cloud storage of personal data)
- OAuth2 flow for Gmail (no password storage)

### Output Modes

#### 📧 Email Mode
- Professional email with subject line
- Tailored to job description
- Includes call to action
- Ready to send via Gmail

#### 📄 Cover Letter Mode
- Formal business letter format
- Detailed experience highlighting
- Company-specific customization
- Professional tone

#### 📱 Short Message Mode
- Concise LinkedIn/networking message
- Under 150 words
- Key qualifications highlighted
- Engaging and professional

## 🛠 Troubleshooting

### Common Issues

1. **Gmail Setup Fails**
   - Ensure `credentials.json` is in the correct folder
   - Check that Gmail API is enabled in Google Cloud Console
   - Try deleting `token.pickle` and re-authenticating

2. **CV Upload Issues**
   - Ensure PDF is not password-protected
   - Try a different PDF if text extraction fails
   - Check file size (should be reasonable)

3. **Generation Errors**
   - Verify Google API key is correct in `.env`
   - Check internet connection
   - Ensure all required fields are filled

### Getting Help
- Check the status messages in the app
- Verify all setup steps are completed
- Ensure dependencies are installed correctly

## 📊 Usage Tips

### For Best Results
1. **Quality CV**: Upload a well-formatted PDF CV
2. **Detailed Job Descriptions**: More context = better output
3. **Complete Profile**: Fill all profile fields for personalization
4. **Review Content**: Always review before sending
5. **Customize Further**: Use generated content as a starting point

### Email Sending Best Practices
- Always review emails before sending
- Verify recipient email address
- Test with your own email first
- Keep track of applications sent

## 🔐 Privacy & Security

- All personal data stored locally on your machine
- No data sent to external servers (except Google APIs)
- Password-protected access to your information
- Gmail OAuth for secure email sending
- You control all your data

## 🚀 Future Enhancements

Potential improvements for future versions:
- Application tracking and follow-up reminders
- Multiple CV support for different roles
- Interview preparation assistance
- Application success analytics
- Integration with job boards
- Feedback learning system
