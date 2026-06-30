from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from functools import wraps

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'  # TODO: Change this in production

# TODO: Add SQLAlchemy configuration here
# from flask_sqlalchemy import SQLAlchemy
# db = SQLAlchemy(app)

# User accounts - TODO: Replace with database
USERS = {
    'user1@example.com': {
        'password': 'password123',
        'name': 'User One',
        'completed_courses': [],
        'quiz_scores': {}
    },
    'user2@example.com': {
        'password': 'password123',
        'name': 'User Two',
        'completed_courses': [],
        'quiz_scores': {}
    },
    'user3@example.com': {
        'password': 'password123',
        'name': 'User Three',
        'completed_courses': [],
        'quiz_scores': {}
    },
    'user4@example.com': {
        'password': 'password123',
        'name': 'User Four',
        'completed_courses': [],
        'quiz_scores': {}
    },
    'user5@example.com': {
        'password': 'password123',
        'name': 'User Five',
        'completed_courses': [],
        'quiz_scores': {}  # {quiz_id: {'score': X, 'total': 7, 'passed': True/False}}
    }
}

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_email' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.context_processor
def inject_user():
    return dict(user_name=session.get('user_name'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if email in USERS and USERS[email]['password'] == password:
            session['user_email'] = email
            session['user_name'] = USERS[email]['name']
            return redirect(url_for('index'))
        else:
            return render_template('login.html', error='Invalid email or password')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/')
@login_required
def index():
    # Get current page from query parameter, default to 1
    page = request.args.get('page', 1, type=int)
    courses_per_page = 10
    
    # Sample course data - TODO: Replace with database queries
    all_courses = [
        {
            'id': 1,
            'title': 'Password Security Essentials',
            'description': 'Learn to create strong passwords and protect your accounts from unauthorized access'
        },
        {
            'id': 2,
            'title': 'Email Security & Phishing Protection',
            'description': 'Identify and avoid phishing scams, secure your email communications'
        },
        {
            'id': 3,
            'title': 'Wi-Fi Security Best Practices',
            'description': 'Secure your home and office networks, protect against Wi-Fi attacks'
        },
        {
            'id': 4,
            'title': 'Social Media Privacy Settings',
            'description': 'Protect your personal information on social platforms and maintain privacy'
        },
        {
            'id': 5,
            'title': 'Malware Detection & Prevention',
            'description': 'Recognize malicious software and protect your devices from infections'
        },
        {
            'id': 6,
            'title': 'Secure Online Shopping',
            'description': 'Shop safely online, protect your payment information and personal data'
        },
        {
            'id': 7,
            'title': 'Two-Factor Authentication Setup',
            'description': 'Add an extra layer of security to your accounts with 2FA implementation'
        },
        {
            'id': 8,
            'title': 'Safe Internet Browsing Habits',
            'description': 'Navigate the web securely and avoid dangerous websites and downloads'
        },
        {
            'id': 9,
            'title': 'Data Backup & Recovery Planning',
            'description': 'Protect your important files with proper backup strategies and recovery plans'
        },
        {
            'id': 10,
            'title': 'Mobile Device Security',
            'description': 'Secure your smartphones and tablets against threats and data breaches'
        },
        {
            'id': 11,
            'title': 'Advanced Password Management',
            'description': 'Master enterprise-level password security and management strategies'
        },
        {
            'id': 12,
            'title': 'Network Security Fundamentals',
            'description': 'Learn essential network protection techniques and protocols'
        },
        {
            'id': 13,
            'title': 'Cyber Threat Intelligence',
            'description': 'Understand threat actors, attack vectors, and intelligence gathering'
        },
        {
            'id': 14,
            'title': 'Secure Software Development',
            'description': 'Build security into applications from the ground up'
        },
        {
            'id': 15,
            'title': 'Cloud Security Architecture',
            'description': 'Design and implement secure cloud infrastructure solutions'
        },
        {
            'id': 16,
            'title': 'Incident Response Planning',
            'description': 'Develop comprehensive security incident response procedures'
        },
        {
            'id': 17,
            'title': 'Digital Forensics Basics',
            'description': 'Learn to collect and analyze digital evidence effectively'
        },
        {
            'id': 18,
            'title': 'Risk Assessment & Management',
            'description': 'Identify, analyze, and mitigate cybersecurity risks'
        },
        {
            'id': 19,
            'title': 'Compliance & Regulations',
            'description': 'Navigate cybersecurity compliance frameworks and requirements'
        },
        {
            'id': 20,
            'title': 'Security Awareness Training',
            'description': 'Design and implement effective security training programs'
        }
    ]
    
    # Get user's completed courses and quiz scores
    user_email = session.get('user_email')
    completed_courses = USERS[user_email]['completed_courses'] if user_email in USERS else []
    quiz_scores = USERS[user_email]['quiz_scores'] if user_email in USERS else {}
    
    # Add completion status to each course
    for course in all_courses:
        course['completed'] = course['id'] in completed_courses
    
    # Get quiz data and add quiz tiles
    quiz_data = get_quiz_data()
    all_quizzes = []
    for quiz_id, quiz in quiz_data.items():
        quiz_info = {
            'id': quiz_id,
            'title': quiz['title'],
            'course_id': quiz['course_id'],
            'type': 'quiz'
        }
        if quiz_id in quiz_scores:
            score_data = quiz_scores[quiz_id]
            quiz_info['completed'] = score_data.get('passed', False)
            quiz_info['score'] = score_data.get('score', 0)
            quiz_info['medal'] = get_medal(quiz_info['score'])
        else:
            quiz_info['completed'] = False
            quiz_info['score'] = 0
            quiz_info['medal'] = None
        all_quizzes.append(quiz_info)
    
    # Count completed courses
    total_courses_completed = len(completed_courses)
    total_courses_count = len(all_courses)
    
    # Calculate pagination
    total_pages = (total_courses_count + courses_per_page - 1) // courses_per_page
    start_idx = (page - 1) * courses_per_page
    end_idx = start_idx + courses_per_page
    courses = all_courses[start_idx:end_idx]
    
    return render_template('index.html', 
                         courses=courses, 
                         quizzes=all_quizzes,
                         current_page=page, 
                         total_pages=total_pages,
                         total_courses_completed=total_courses_completed,
                         total_courses=total_courses_count,
                         user_name=session.get('user_name'))

@app.route('/complete-course/<int:course_id>', methods=['POST'])
@login_required
def complete_course(course_id):
    user_email = session.get('user_email')
    if user_email and user_email in USERS:
        if course_id not in USERS[user_email]['completed_courses']:
            USERS[user_email]['completed_courses'].append(course_id)
    return jsonify({'success': True})

@app.route('/courses/<int:course_id>')
@login_required
def course_detail(course_id):
    # Sample course data - TODO: Replace with database queries
    courses_data = {
        1: {
            'id': 1,
            'title': 'Password Security Essentials',
            'description': 'Learn to create strong passwords and protect your accounts from unauthorized access',
            'cards': [
                {
                    'id': 1,
                    'title': 'Creating Strong Passwords',
                    'content': 'Use at least 12 characters with a mix of uppercase, lowercase, numbers, and symbols. Avoid personal information and common words. Consider using passphrases instead of passwords.'
                },
                {
                    'id': 2,
                    'title': 'Password Managers',
                    'content': 'Password managers generate, store, and autofill strong passwords. They encrypt your data and sync across devices, making it easy to use unique passwords for every account.'
                },
                {
                    'id': 3,
                    'title': 'Password Security Habits',
                    'content': 'Never share passwords, avoid using the same password for multiple accounts, and change passwords immediately if you suspect a breach. Regularly review your password security.'
                }
            ]
        },
        2: {
            'id': 2,
            'title': 'Email Security & Phishing Protection',
            'description': 'Identify and avoid phishing scams, secure your email communications',
            'cards': [
                {
                    'id': 1,
                    'title': 'Recognizing Phishing Emails',
                    'content': 'Look for suspicious sender addresses, urgent language, spelling errors, and requests for personal information. Always verify unexpected requests through official channels.'
                },
                {
                    'id': 2,
                    'title': 'Email Security Best Practices',
                    'content': 'Use strong passwords, enable two-factor authentication, be cautious with attachments, and avoid clicking links in suspicious emails. Keep your email client updated.'
                },
                {
                    'id': 3,
                    'title': 'Protecting Personal Information',
                    'content': 'Never share sensitive information via email. Use encrypted email services for sensitive communications and be selective about what you share online.'
                }
            ]
        },
        3: {
            'id': 3,
            'title': 'Wi-Fi Security Best Practices',
            'description': 'Secure your home and office networks, protect against Wi-Fi attacks',
            'cards': [
                {
                    'id': 1,
                    'title': 'Secure Wi-Fi Setup',
                    'content': 'Change default router passwords, use WPA3 encryption, disable WPS, and hide your network name (SSID) to prevent unauthorized access.'
                },
                {
                    'id': 2,
                    'title': 'Public Wi-Fi Safety',
                    'content': 'Avoid accessing sensitive accounts on public Wi-Fi. Use VPN services, avoid online banking, and be cautious of fake hotspot networks.'
                },
                {
                    'id': 3,
                    'title': 'Network Monitoring',
                    'content': 'Regularly check connected devices, monitor network traffic, update router firmware, and use network security tools to detect intrusions.'
                }
            ]
        },
        4: {
            'id': 4,
            'title': 'Social Media Privacy Settings',
            'description': 'Protect your personal information on social platforms and maintain privacy',
            'cards': [
                {
                    'id': 1,
                    'title': 'Privacy Settings Review',
                    'content': 'Regularly review and update privacy settings on all social platforms. Limit who can see your posts, profile information, and contact details.'
                },
                {
                    'id': 2,
                    'title': 'Information Sharing Limits',
                    'content': 'Be cautious about sharing personal information, location data, and sensitive details. Consider the long-term impact of what you post online.'
                },
                {
                    'id': 3,
                    'title': 'Account Security',
                    'content': 'Use strong passwords, enable two-factor authentication, be wary of friend requests from strangers, and regularly review your friend lists.'
                }
            ]
        },
        5: {
            'id': 5,
            'title': 'Malware Detection & Prevention',
            'description': 'Recognize malicious software and protect your devices from infections',
            'cards': [
                {
                    'id': 1,
                    'title': 'Common Malware Types',
                    'content': 'Learn about viruses, trojans, ransomware, spyware, and adware. Understand how they spread and what damage they can cause to your devices.'
                },
                {
                    'id': 2,
                    'title': 'Prevention Strategies',
                    'content': 'Keep software updated, use reputable antivirus software, avoid suspicious downloads, and be cautious with email attachments and links.'
                },
                {
                    'id': 3,
                    'title': 'Detection and Removal',
                    'content': 'Recognize signs of malware infection, run regular system scans, and know how to safely remove malicious software from your devices.'
                }
            ]
        },
        6: {
            'id': 6,
            'title': 'Secure Online Shopping',
            'description': 'Shop safely online, protect your payment information and personal data',
            'cards': [
                {
                    'id': 1,
                    'title': 'Safe Shopping Websites',
                    'content': 'Shop only on reputable websites with HTTPS encryption, verified payment processors, and clear privacy policies. Check for security badges and customer reviews.'
                },
                {
                    'id': 2,
                    'title': 'Payment Security',
                    'content': 'Use credit cards instead of debit cards, consider virtual credit cards, avoid saving payment information on websites, and monitor your statements regularly.'
                },
                {
                    'id': 3,
                    'title': 'Personal Information Protection',
                    'content': 'Only provide necessary information, use strong passwords for shopping accounts, enable two-factor authentication, and be cautious of email confirmations.'
                }
            ]
        },
        7: {
            'id': 7,
            'title': 'Two-Factor Authentication Setup',
            'description': 'Add an extra layer of security to your accounts with 2FA implementation',
            'cards': [
                {
                    'id': 1,
                    'title': 'Understanding 2FA',
                    'content': 'Two-factor authentication adds a second verification step beyond your password, typically using your phone, email, or authenticator app for additional security.'
                },
                {
                    'id': 2,
                    'title': 'Setting Up 2FA',
                    'content': 'Enable 2FA on important accounts like banking, email, and social media. Use authenticator apps like Google Authenticator or Authy for better security.'
                },
                {
                    'id': 3,
                    'title': 'Backup and Recovery',
                    'content': 'Save backup codes in a secure location, have multiple 2FA methods set up, and understand recovery options in case you lose access to your device.'
                }
            ]
        },
        8: {
            'id': 8,
            'title': 'Safe Internet Browsing Habits',
            'description': 'Navigate the web securely and avoid dangerous websites and downloads',
            'cards': [
                {
                    'id': 1,
                    'title': 'Browser Security Settings',
                    'content': 'Keep your browser updated, enable security features, use ad blockers, disable unnecessary plugins, and clear browsing data regularly.'
                },
                {
                    'id': 2,
                    'title': 'Website Verification',
                    'content': 'Check URLs carefully, look for HTTPS encryption, verify website legitimacy, and be cautious of shortened links and suspicious domains.'
                },
                {
                    'id': 3,
                    'title': 'Download Safety',
                    'content': 'Only download from official sources, scan downloads with antivirus software, avoid pirated software, and be cautious of free software offers.'
                }
            ]
        },
        9: {
            'id': 9,
            'title': 'Data Backup & Recovery Planning',
            'description': 'Protect your important files with proper backup strategies and recovery plans',
            'cards': [
                {
                    'id': 1,
                    'title': 'Backup Strategies',
                    'content': 'Use the 3-2-1 rule: 3 copies of data, 2 different storage types, 1 offsite backup. Include cloud storage, external drives, and automated backups.'
                },
                {
                    'id': 2,
                    'title': 'Important Data Identification',
                    'content': 'Identify critical files like documents, photos, financial records, and work files. Prioritize backing up irreplaceable personal and professional data.'
                },
                {
                    'id': 3,
                    'title': 'Recovery Planning',
                    'content': 'Test backup restoration regularly, document recovery procedures, keep backup locations secure, and have a plan for different types of data loss scenarios.'
                }
            ]
        },
        10: {
            'id': 10,
            'title': 'Mobile Device Security',
            'description': 'Secure your smartphones and tablets against threats and data breaches',
            'cards': [
                {
                    'id': 1,
                    'title': 'Device Security Basics',
                    'content': 'Use screen locks (PIN, pattern, fingerprint, face recognition), keep devices updated, enable device encryption, and use strong passwords for all accounts.'
                },
                {
                    'id': 2,
                    'title': 'App Security',
                    'content': 'Download apps only from official stores, review app permissions, keep apps updated, uninstall unused apps, and be cautious of app requests for sensitive data.'
                },
                {
                    'id': 3,
                    'title': 'Network and Data Protection',
                    'content': 'Use secure Wi-Fi networks, avoid public charging stations, enable remote wipe capabilities, and be cautious about sharing location and personal data.'
                }
            ]
        }
    }
    
    course = courses_data.get(course_id)
    if not course:
        return "Course not found", 404
    
    # Check if course is completed
    user_email = session.get('user_email')
    completed_courses = USERS[user_email]['completed_courses'] if user_email in USERS else []
    course['is_completed'] = course_id in completed_courses
    
    return render_template('course_detail.html', course=course, course_id=course_id)

@app.route('/videos/<int:video_id>')
@login_required
def video_detail(video_id):
    # Sample video data - TODO: Replace with database queries
    videos_data = {
        11: {
            'id': 11,
            'title': 'Advanced Password Management',
            'description': 'Master enterprise-level password security and management strategies',
            'video_url': 'https://www.youtube.com/watch?v=xwXJDseYLws'
        },
        12: {
            'id': 12,
            'title': 'Network Security Fundamentals',
            'description': 'Learn essential network protection techniques and protocols',
            'video_url': 'https://www.youtube.com/watch?v=xwXJDseYLws'
        },
        13: {
            'id': 13,
            'title': 'Cyber Threat Intelligence',
            'description': 'Understand threat actors, attack vectors, and intelligence gathering',
            'video_url': 'https://www.youtube.com/watch?v=xwXJDseYLws'
        },
        14: {
            'id': 14,
            'title': 'Secure Software Development',
            'description': 'Build security into applications from the ground up',
            'video_url': 'https://www.youtube.com/watch?v=xwXJDseYLws'
        },
        15: {
            'id': 15,
            'title': 'Cloud Security Architecture',
            'description': 'Design and implement secure cloud infrastructure solutions',
            'video_url': 'https://www.youtube.com/watch?v=xwXJDseYLws'
        },
        16: {
            'id': 16,
            'title': 'Incident Response Planning',
            'description': 'Develop comprehensive security incident response procedures',
            'video_url': 'https://www.youtube.com/watch?v=xwXJDseYLws'
        },
        17: {
            'id': 17,
            'title': 'Digital Forensics Basics',
            'description': 'Learn to collect and analyze digital evidence effectively',
            'video_url': 'https://www.youtube.com/watch?v=xwXJDseYLws'
        },
        18: {
            'id': 18,
            'title': 'Risk Assessment & Management',
            'description': 'Identify, analyze, and mitigate cybersecurity risks',
            'video_url': 'https://www.youtube.com/watch?v=xwXJDseYLws'
        },
        19: {
            'id': 19,
            'title': 'Compliance & Regulations',
            'description': 'Navigate cybersecurity compliance frameworks and requirements',
            'video_url': 'https://www.youtube.com/watch?v=xwXJDseYLws'
        },
        20: {
            'id': 20,
            'title': 'Security Awareness Training',
            'description': 'Design and implement effective security training programs',
            'video_url': 'https://www.youtube.com/watch?v=xwXJDseYLws'
        }
    }
    
    video = videos_data.get(video_id)
    if not video:
        return "Video not found", 404
    
    return render_template('video_detail.html', video=video)

def get_quiz_data():
    """Returns quiz data for all courses"""
    return {
        1: {
            'id': 1,
            'course_id': 1,
            'title': 'Password Security Essentials Quiz',
            'questions': [
                {
                    'id': 1,
                    'question': 'What is the minimum recommended length for a strong password?',
                    'type': 'single',
                    'options': ['6 characters', '8 characters', '12 characters', '16 characters', '20 characters'],
                    'correct': [2],
                    'explanation': 'A minimum of 12 characters is recommended for strong passwords.'
                },
                {
                    'id': 2,
                    'question': 'Which of the following should be included in a strong password? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Uppercase letters', 'Lowercase letters', 'Numbers', 'Special symbols', 'Personal information'],
                    'correct': [0, 1, 2, 3],
                    'explanation': 'Strong passwords should include uppercase, lowercase, numbers, and symbols, but NOT personal information.'
                },
                {
                    'id': 3,
                    'question': 'What is the main advantage of using a password manager?',
                    'type': 'single',
                    'options': ['It remembers passwords for you', 'It generates unique passwords for each account', 'It encrypts your passwords', 'All of the above', 'None of the above'],
                    'correct': [3],
                    'explanation': 'Password managers do all of these: remember passwords, generate unique ones, and encrypt them securely.'
                },
                {
                    'id': 4,
                    'question': 'True or False: You should use the same password for multiple accounts if it is strong.',
                    'type': 'single',
                    'options': ['True', 'False'],
                    'correct': [1],
                    'explanation': 'Even strong passwords should never be reused across multiple accounts.'
                },
                {
                    'id': 5,
                    'question': 'When should you change your password immediately? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['If you suspect a breach', 'If you shared it with someone', 'If it appears in a data breach', 'Every month', 'When you forget it'],
                    'correct': [0, 1, 2],
                    'explanation': 'Change passwords immediately if breached, shared, or found in a data breach.'
                },
                {
                    'id': 6,
                    'question': 'What is a passphrase?',
                    'type': 'single',
                    'options': ['A series of random characters', 'A sequence of words that form a memorable phrase', 'A password that uses only letters', 'A password shorter than 8 characters', 'A password that uses only numbers'],
                    'correct': [1],
                    'explanation': 'A passphrase is a sequence of words that forms a memorable but secure phrase.'
                },
                {
                    'id': 7,
                    'question': 'Which is the most secure method for storing passwords?',
                    'type': 'single',
                    'options': ['Writing them in a notebook', 'Storing them in a text file', 'Using a reputable password manager', 'Emailing them to yourself', 'Storing them in browser settings'],
                    'correct': [2],
                    'explanation': 'Reputable password managers use encryption and are the most secure method.'
                }
            ]
        },
        2: {
            'id': 2,
            'course_id': 2,
            'title': 'Email Security & Phishing Protection Quiz',
            'questions': [
                {
                    'id': 1,
                    'question': 'What is a common sign of a phishing email?',
                    'type': 'single',
                    'options': ['Official company logo', 'Urgent language asking for immediate action', 'Proper grammar and spelling', 'Professional email address', 'All emails are safe'],
                    'correct': [1],
                    'explanation': 'Phishing emails often use urgent language to pressure you into acting quickly.'
                },
                {
                    'id': 2,
                    'question': 'Which email elements should you check to identify phishing? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Sender email address', 'Spelling and grammar errors', 'Suspicious links', 'Unexpected attachments', 'All of the above'],
                    'correct': [0, 1, 2, 3],
                    'explanation': 'All of these are important indicators of phishing attempts.'
                },
                {
                    'id': 3,
                    'question': 'What should you do if you receive a suspicious email?',
                    'type': 'single',
                    'options': ['Click on links to verify', 'Reply to confirm it is legitimate', 'Verify through official channels', 'Forward it to friends', 'Ignore all emails'],
                    'correct': [2],
                    'explanation': 'Always verify suspicious emails through official channels, never click links or reply.'
                },
                {
                    'id': 4,
                    'question': 'True or False: Legitimate companies will never ask for your password via email.',
                    'type': 'single',
                    'options': ['True', 'False'],
                    'correct': [0],
                    'explanation': 'Legitimate companies will NEVER ask for passwords via email.'
                },
                {
                    'id': 5,
                    'question': 'What is email spoofing?',
                    'type': 'single',
                    'options': ['A type of email encryption', 'Forging the sender address to appear from someone else', 'Blocking spam emails', 'A secure email service', 'Email forwarding'],
                    'correct': [1],
                    'explanation': 'Email spoofing is when attackers forge the sender address to appear legitimate.'
                },
                {
                    'id': 6,
                    'question': 'Which security measure helps protect against phishing? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Two-factor authentication', 'Email filtering', 'Security awareness training', 'Verifying sender identity', 'All of the above'],
                    'correct': [4],
                    'explanation': 'All of these measures help protect against phishing attacks.'
                },
                {
                    'id': 7,
                    'question': 'What should you do before clicking a link in an email?',
                    'type': 'single',
                    'options': ['Click immediately if it looks official', 'Hover over the link to see the actual URL', 'Trust the displayed text', 'Forward the email first', 'Never click links'],
                    'correct': [1],
                    'explanation': 'Always hover over links to verify the actual destination URL before clicking.'
                }
            ]
        },
        3: {
            'id': 3,
            'course_id': 3,
            'title': 'Wi-Fi Security Best Practices Quiz',
            'questions': [
                {
                    'id': 1,
                    'question': 'What is the most secure Wi-Fi encryption standard?',
                    'type': 'single',
                    'options': ['WEP', 'WPA', 'WPA2', 'WPA3', 'No encryption'],
                    'correct': [3],
                    'explanation': 'WPA3 is the most secure and latest Wi-Fi encryption standard.'
                },
                {
                    'id': 2,
                    'question': 'What should you do to secure your home Wi-Fi? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Change default router password', 'Hide SSID', 'Disable WPS', 'Use strong encryption', 'All of the above'],
                    'correct': [4],
                    'explanation': 'All of these measures help secure your home Wi-Fi network.'
                },
                {
                    'id': 3,
                    'question': 'Why should you avoid using public Wi-Fi for sensitive activities?',
                    'type': 'single',
                    'options': ['It is always slow', 'It may be unencrypted or monitored', 'It costs money', 'It requires a password', 'Public Wi-Fi is always safe'],
                    'correct': [1],
                    'explanation': 'Public Wi-Fi may be unencrypted or monitored by attackers.'
                },
                {
                    'id': 4,
                    'question': 'What is a VPN and why is it useful on public Wi-Fi?',
                    'type': 'single',
                    'options': ['Virtual Private Network that encrypts your connection', 'A password manager', 'A type of Wi-Fi router', 'An email service', 'A browser extension'],
                    'correct': [0],
                    'explanation': 'A VPN encrypts your connection, making it safer to use public Wi-Fi.'
                },
                {
                    'id': 5,
                    'question': 'What is WPS and why might it be a security risk?',
                    'type': 'single',
                    'options': ['Wi-Fi Protected Setup that can be easily hacked', 'A secure encryption method', 'A password protocol', 'A network monitoring tool', 'A VPN service'],
                    'correct': [0],
                    'explanation': 'WPS (Wi-Fi Protected Setup) has known vulnerabilities and should be disabled.'
                },
                {
                    'id': 6,
                    'question': 'Which activities should you avoid on public Wi-Fi? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Online banking', 'Shopping with credit cards', 'Accessing email', 'Social media', 'All sensitive activities'],
                    'correct': [0, 1, 2, 4],
                    'explanation': 'Avoid all sensitive activities like banking, shopping, and email on public Wi-Fi.'
                },
                {
                    'id': 7,
                    'question': 'How often should you update your router firmware?',
                    'type': 'single',
                    'options': ['Never', 'Only when problems occur', 'Regularly, as updates become available', 'Once a year', 'Only when installing new devices'],
                    'correct': [2],
                    'explanation': 'Update router firmware regularly to patch security vulnerabilities.'
                }
            ]
        },
        4: {
            'id': 4,
            'course_id': 4,
            'title': 'Social Media Privacy Settings Quiz',
            'questions': [
                {
                    'id': 1,
                    'question': 'What should you regularly review on social media platforms?',
                    'type': 'single',
                    'options': ['Friend requests', 'Privacy settings', 'Old posts', 'All of the above', 'Nothing'],
                    'correct': [3],
                    'explanation': 'You should regularly review privacy settings, friend lists, and old posts to maintain security.'
                },
                {
                    'id': 2,
                    'question': 'Which information should you avoid sharing on social media? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Home address', 'Phone number', 'Birth date', 'Vacation plans', 'All personal information'],
                    'correct': [0, 1, 2, 3, 4],
                    'explanation': 'Avoid sharing any personal information that could be used for identity theft or burglary.'
                },
                {
                    'id': 3,
                    'question': 'True or False: Setting your profile to "Friends Only" provides complete privacy.',
                    'type': 'single',
                    'options': ['True', 'False'],
                    'correct': [1],
                    'explanation': 'Even "Friends Only" settings don\'t guarantee complete privacy - friends can share your content.'
                },
                {
                    'id': 4,
                    'question': 'What is the risk of accepting friend requests from strangers?',
                    'type': 'single',
                    'options': ['No risk', 'They can see your personal information', 'They can share your posts', 'Both B and C', 'All of the above'],
                    'correct': [3],
                    'explanation': 'Strangers can access your information and share your posts, potentially exposing you to scams.'
                },
                {
                    'id': 5,
                    'question': 'How often should you review your social media privacy settings?',
                    'type': 'single',
                    'options': ['Never', 'Once a year', 'Every few months', 'Only when prompted', 'Weekly'],
                    'correct': [2],
                    'explanation': 'Review privacy settings every few months as platforms frequently update their features.'
                },
                {
                    'id': 6,
                    'question': 'What should you do before posting photos with location data?',
                    'type': 'single',
                    'options': ['Post immediately', 'Remove location data', 'Share with everyone', 'Tag all friends', 'Post without thinking'],
                    'correct': [1],
                    'explanation': 'Always remove location data from photos to prevent revealing your whereabouts.'
                },
                {
                    'id': 7,
                    'question': 'Which security feature should you enable on all social media accounts? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Two-factor authentication', 'Login alerts', 'Strong passwords', 'Privacy settings', 'All of the above'],
                    'correct': [4],
                    'explanation': 'Enable all security features including 2FA, login alerts, strong passwords, and privacy settings.'
                }
            ]
        },
        5: {
            'id': 5,
            'course_id': 5,
            'title': 'Malware Detection & Prevention Quiz',
            'questions': [
                {
                    'id': 1,
                    'question': 'What is malware?',
                    'type': 'single',
                    'options': ['Helpful software', 'Malicious software designed to harm devices', 'A type of antivirus', 'A security tool', 'A browser extension'],
                    'correct': [1],
                    'explanation': 'Malware is malicious software designed to damage, disrupt, or gain unauthorized access to computer systems.'
                },
                {
                    'id': 2,
                    'question': 'Which are common types of malware? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Viruses', 'Trojans', 'Ransomware', 'Spyware', 'All of the above'],
                    'correct': [4],
                    'explanation': 'All of these are common types of malware that can infect your devices.'
                },
                {
                    'id': 3,
                    'question': 'What is the best way to prevent malware infections?',
                    'type': 'single',
                    'options': ['Avoid all downloads', 'Use reputable antivirus software and keep it updated', 'Only download from email', 'Ignore security updates', 'Disable firewalls'],
                    'correct': [1],
                    'explanation': 'Use reputable antivirus software, keep it updated, and practice safe browsing habits.'
                },
                {
                    'id': 4,
                    'question': 'True or False: You should open email attachments from unknown senders.',
                    'type': 'single',
                    'options': ['True', 'False'],
                    'correct': [1],
                    'explanation': 'Never open email attachments from unknown senders as they may contain malware.'
                },
                {
                    'id': 5,
                    'question': 'What are signs that your device might be infected with malware? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Slow performance', 'Unexpected pop-ups', 'Unusual network activity', 'Files disappearing', 'All of the above'],
                    'correct': [4],
                    'explanation': 'All of these can be signs of malware infection.'
                },
                {
                    'id': 6,
                    'question': 'What should you do if you suspect malware infection?',
                    'type': 'single',
                    'options': ['Ignore it', 'Run a full system scan immediately', 'Continue using the device normally', 'Share files with others', 'Download more software'],
                    'correct': [1],
                    'explanation': 'Run a full system scan with updated antivirus software immediately if you suspect infection.'
                },
                {
                    'id': 7,
                    'question': 'How can you protect against ransomware?',
                    'type': 'single',
                    'options': ['Pay the ransom', 'Regular backups and updated security software', 'Ignore security warnings', 'Disable antivirus', 'Open suspicious links'],
                    'correct': [1],
                    'explanation': 'Regular backups and updated security software are the best protection against ransomware.'
                }
            ]
        },
        6: {
            'id': 6,
            'course_id': 6,
            'title': 'Secure Online Shopping Quiz',
            'questions': [
                {
                    'id': 1,
                    'question': 'What indicates a secure shopping website?',
                    'type': 'single',
                    'options': ['HTTP in the URL', 'HTTPS and a padlock icon', 'No security indicators', 'Generic URLs', 'Suspicious domain names'],
                    'correct': [1],
                    'explanation': 'Look for HTTPS and a padlock icon, which indicate encrypted connections.'
                },
                {
                    'id': 2,
                    'question': 'Which payment method is safer for online shopping? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Credit cards', 'Debit cards', 'Virtual credit cards', 'Bank transfers', 'Credit cards and virtual credit cards'],
                    'correct': [0, 2],
                    'explanation': 'Credit cards and virtual credit cards offer better fraud protection than debit cards.'
                },
                {
                    'id': 3,
                    'question': 'True or False: You should save your payment information on shopping websites for convenience.',
                    'type': 'single',
                    'options': ['True', 'False'],
                    'correct': [1],
                    'explanation': 'Avoid saving payment information on websites to reduce risk if the site is compromised.'
                },
                {
                    'id': 4,
                    'question': 'What should you check before making an online purchase? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Website security (HTTPS)', 'Return policy', 'Customer reviews', 'Contact information', 'All of the above'],
                    'correct': [4],
                    'explanation': 'Verify all of these before making online purchases.'
                },
                {
                    'id': 5,
                    'question': 'What is a red flag when shopping online?',
                    'type': 'single',
                    'options': ['Clear return policy', 'Suspiciously low prices', 'Customer reviews', 'Secure checkout', 'Verified payment processor'],
                    'correct': [1],
                    'explanation': 'Suspiciously low prices can indicate scams or counterfeit products.'
                },
                {
                    'id': 6,
                    'question': 'How should you monitor your accounts after online shopping?',
                    'type': 'single',
                    'options': ['Never check', 'Regularly review statements', 'Ignore transactions', 'Only check monthly', 'Delete statements'],
                    'correct': [1],
                    'explanation': 'Regularly review your account statements for unauthorized transactions.'
                },
                {
                    'id': 7,
                    'question': 'What should you do if you notice unauthorized charges?',
                    'type': 'single',
                    'options': ['Ignore them', 'Contact your bank immediately', 'Wait a month', 'Continue shopping', 'Share account details'],
                    'correct': [1],
                    'explanation': 'Contact your bank immediately to report unauthorized charges and prevent further fraud.'
                }
            ]
        },
        7: {
            'id': 7,
            'course_id': 7,
            'title': 'Two-Factor Authentication Setup Quiz',
            'questions': [
                {
                    'id': 1,
                    'question': 'What is two-factor authentication (2FA)?',
                    'type': 'single',
                    'options': ['Using two passwords', 'An additional security layer beyond passwords', 'Two email addresses', 'Double login', 'A type of malware'],
                    'correct': [1],
                    'explanation': '2FA adds an additional verification step beyond your password for enhanced security.'
                },
                {
                    'id': 2,
                    'question': 'Which methods can be used for 2FA? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['SMS codes', 'Authenticator apps', 'Email codes', 'Biometric verification', 'All of the above'],
                    'correct': [4],
                    'explanation': '2FA can use SMS, authenticator apps, email codes, or biometric verification.'
                },
                {
                    'id': 3,
                    'question': 'Which is the most secure 2FA method?',
                    'type': 'single',
                    'options': ['SMS', 'Email', 'Authenticator apps', 'Phone calls', 'All are equally secure'],
                    'correct': [2],
                    'explanation': 'Authenticator apps are more secure than SMS as they are less vulnerable to SIM swapping attacks.'
                },
                {
                    'id': 4,
                    'question': 'On which accounts should you enable 2FA? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Banking accounts', 'Email accounts', 'Social media', 'All important accounts', 'None'],
                    'correct': [0, 1, 2, 3],
                    'explanation': 'Enable 2FA on all important accounts including banking, email, and social media.'
                },
                {
                    'id': 5,
                    'question': 'What should you do with backup codes?',
                    'type': 'single',
                    'options': ['Share them', 'Save them securely', 'Delete them', 'Post them online', 'Ignore them'],
                    'correct': [1],
                    'explanation': 'Save backup codes in a secure location in case you lose access to your 2FA device.'
                },
                {
                    'id': 6,
                    'question': 'True or False: 2FA makes your accounts completely invulnerable to attacks.',
                    'type': 'single',
                    'options': ['True', 'False'],
                    'correct': [1],
                    'explanation': 'While 2FA significantly improves security, no security measure is 100% foolproof.'
                },
                {
                    'id': 7,
                    'question': 'What should you do if you lose access to your 2FA device?',
                    'type': 'single',
                    'options': ['Create new accounts', 'Use backup codes or recovery options', 'Give up', 'Share password', 'Disable 2FA permanently'],
                    'correct': [1],
                    'explanation': 'Use backup codes or account recovery options to regain access if you lose your 2FA device.'
                }
            ]
        },
        8: {
            'id': 8,
            'course_id': 8,
            'title': 'Safe Internet Browsing Habits Quiz',
            'questions': [
                {
                    'id': 1,
                    'question': 'What should you check before visiting a website?',
                    'type': 'single',
                    'options': ['Nothing', 'The URL for HTTPS', 'Only the domain name', 'Website colors', 'Number of links'],
                    'correct': [1],
                    'explanation': 'Always check for HTTPS encryption (padlock icon) before entering sensitive information.'
                },
                {
                    'id': 2,
                    'question': 'Which browser security practices should you follow? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Keep browser updated', 'Use ad blockers', 'Clear browsing data regularly', 'Disable unnecessary plugins', 'All of the above'],
                    'correct': [4],
                    'explanation': 'All of these practices help maintain browser security.'
                },
                {
                    'id': 3,
                    'question': 'What is a dangerous sign when browsing?',
                    'type': 'single',
                    'options': ['HTTPS encryption', 'Browser security warnings', 'Updated browser', 'Legitimate URLs', 'Verified certificates'],
                    'correct': [1],
                    'explanation': 'Browser security warnings indicate potential threats - take them seriously.'
                },
                {
                    'id': 4,
                    'question': 'True or False: You should download software only from official sources.',
                    'type': 'single',
                    'options': ['True', 'False'],
                    'correct': [0],
                    'explanation': 'Always download software from official, verified sources to avoid malware.'
                },
                {
                    'id': 5,
                    'question': 'What should you do with shortened URLs?',
                    'type': 'single',
                    'options': ['Click immediately', 'Be cautious and verify destination', 'Share with everyone', 'Trust all shortened links', 'Use for banking'],
                    'correct': [1],
                    'explanation': 'Be cautious with shortened URLs - verify the destination before clicking.'
                },
                {
                    'id': 6,
                    'question': 'Which downloads are safe? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['From official websites', 'Verified software', 'Scanned with antivirus', 'From email attachments', 'From official websites, verified software, and scanned files'],
                    'correct': [0, 1, 2],
                    'explanation': 'Only download from official websites, verified software, and always scan with antivirus.'
                },
                {
                    'id': 7,
                    'question': 'How often should you update your browser?',
                    'type': 'single',
                    'options': ['Never', 'When updates are available', 'Once a year', 'Only when it breaks', 'Ignore updates'],
                    'correct': [1],
                    'explanation': 'Update your browser whenever updates are available to patch security vulnerabilities.'
                }
            ]
        },
        9: {
            'id': 9,
            'course_id': 9,
            'title': 'Data Backup & Recovery Planning Quiz',
            'questions': [
                {
                    'id': 1,
                    'question': 'What is the 3-2-1 backup rule?',
                    'type': 'single',
                    'options': ['3 backups, 2 types, 1 location', '3 copies, 2 different storage types, 1 offsite', '3 devices, 2 formats, 1 time', '3 files, 2 folders, 1 drive', 'No specific rule'],
                    'correct': [1],
                    'explanation': 'The 3-2-1 rule: 3 copies of data, 2 different storage types, 1 offsite backup.'
                },
                {
                    'id': 2,
                    'question': 'Which data should you prioritize for backup? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Documents', 'Photos', 'Financial records', 'Work files', 'All important data'],
                    'correct': [4],
                    'explanation': 'Back up all irreplaceable and important data including documents, photos, and work files.'
                },
                {
                    'id': 3,
                    'question': 'True or False: Cloud storage alone is sufficient for backups.',
                    'type': 'single',
                    'options': ['True', 'False'],
                    'correct': [1],
                    'explanation': 'Use multiple backup methods including cloud, external drives, and local backups.'
                },
                {
                    'id': 4,
                    'question': 'How often should you test your backups?',
                    'type': 'single',
                    'options': ['Never', 'Once a year', 'Regularly', 'Only when needed', 'When data is lost'],
                    'correct': [2],
                    'explanation': 'Regularly test backup restoration to ensure your backups are working correctly.'
                },
                {
                    'id': 5,
                    'question': 'What are good backup storage options? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Cloud storage', 'External hard drives', 'USB drives', 'Network-attached storage', 'All of the above'],
                    'correct': [4],
                    'explanation': 'Use a combination of cloud storage, external drives, and other backup solutions.'
                },
                {
                    'id': 6,
                    'question': 'What should be included in a recovery plan?',
                    'type': 'single',
                    'options': ['Only backup locations', 'Recovery procedures and backup locations', 'Nothing specific', 'Old files only', 'Duplicate data'],
                    'correct': [1],
                    'explanation': 'A recovery plan should include both backup locations and step-by-step recovery procedures.'
                },
                {
                    'id': 7,
                    'question': 'Why is offsite backup important?',
                    'type': 'single',
                    'options': ['It is not important', 'Protects against physical disasters', 'It is cheaper', 'It is faster', 'It requires no maintenance'],
                    'correct': [1],
                    'explanation': 'Offsite backups protect your data from physical disasters like fires or floods.'
                }
            ]
        },
        10: {
            'id': 10,
            'course_id': 10,
            'title': 'Mobile Device Security Quiz',
            'questions': [
                {
                    'id': 1,
                    'question': 'What is the most important security feature for mobile devices?',
                    'type': 'single',
                    'options': ['Screen lock', 'App store', 'Camera', 'Games', 'Wallpaper'],
                    'correct': [0],
                    'explanation': 'Screen locks (PIN, pattern, fingerprint, face recognition) are essential for device security.'
                },
                {
                    'id': 2,
                    'question': 'Where should you download mobile apps from? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Official app stores only', 'Third-party websites', 'Email links', 'Social media', 'Official app stores only'],
                    'correct': [0],
                    'explanation': 'Always download apps from official app stores (Google Play, Apple App Store) to avoid malware.'
                },
                {
                    'id': 3,
                    'question': 'True or False: You should review app permissions before installing.',
                    'type': 'single',
                    'options': ['True', 'False'],
                    'correct': [0],
                    'explanation': 'Always review app permissions to ensure apps only access necessary data and features.'
                },
                {
                    'id': 4,
                    'question': 'What should you do with unused apps?',
                    'type': 'single',
                    'options': ['Keep them all', 'Uninstall unused apps', 'Update them constantly', 'Share them', 'Ignore them'],
                    'correct': [1],
                    'explanation': 'Uninstall unused apps to reduce attack surface and free up space.'
                },
                {
                    'id': 5,
                    'question': 'Which practices protect mobile devices? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Keep OS updated', 'Use secure Wi-Fi', 'Enable remote wipe', 'Use strong passwords', 'All of the above'],
                    'correct': [4],
                    'explanation': 'All of these practices help protect mobile devices from threats.'
                },
                {
                    'id': 6,
                    'question': 'What is risky about public charging stations?',
                    'type': 'single',
                    'options': ['Nothing', 'Juice jacking attacks', 'They are slow', 'They cost money', 'They are unreliable'],
                    'correct': [1],
                    'explanation': 'Public charging stations can be used for "juice jacking" attacks to steal data or install malware.'
                },
                {
                    'id': 7,
                    'question': 'How should you handle location services?',
                    'type': 'single',
                    'options': ['Always enable', 'Enable only when needed', 'Never enable', 'Share with all apps', 'Ignore settings'],
                    'correct': [1],
                    'explanation': 'Enable location services only when needed to protect your privacy and location data.'
                }
            ]
        },
        11: {
            'id': 11,
            'course_id': 11,
            'title': 'Advanced Password Management Quiz',
            'questions': [
                {
                    'id': 1,
                    'question': 'What is enterprise password management?',
                    'type': 'single',
                    'options': ['Personal passwords', 'Organized password policies for businesses', 'No passwords', 'Simple passwords', 'Shared passwords'],
                    'correct': [1],
                    'explanation': 'Enterprise password management involves organized policies and tools for business password security.'
                },
                {
                    'id': 2,
                    'question': 'Which features are important in enterprise password managers? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Centralized management', 'Access controls', 'Audit logging', 'Password sharing policies', 'All of the above'],
                    'correct': [4],
                    'explanation': 'Enterprise password managers should include all these features for comprehensive security.'
                },
                {
                    'id': 3,
                    'question': 'True or False: Employees should share passwords via email in enterprises.',
                    'type': 'single',
                    'options': ['True', 'False'],
                    'correct': [1],
                    'explanation': 'Never share passwords via email - use secure password sharing features in password managers.'
                },
                {
                    'id': 4,
                    'question': 'What is password rotation?',
                    'type': 'single',
                    'options': ['Changing passwords regularly', 'Rotating password fields', 'Sharing passwords', 'Forgetting passwords', 'Using weak passwords'],
                    'correct': [0],
                    'explanation': 'Password rotation is the practice of changing passwords at regular intervals for security.'
                },
                {
                    'id': 5,
                    'question': 'Which policies should enterprises enforce? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Complex password requirements', 'Regular password changes', 'No password reuse', 'Multi-factor authentication', 'All of the above'],
                    'correct': [4],
                    'explanation': 'Enterprises should enforce all these password policies for maximum security.'
                },
                {
                    'id': 6,
                    'question': 'What is single sign-on (SSO)?',
                    'type': 'single',
                    'options': ['One password for everything', 'Using multiple passwords', 'A centralized authentication system', 'No authentication', 'Weak passwords'],
                    'correct': [2],
                    'explanation': 'SSO allows users to authenticate once and access multiple systems without separate logins.'
                },
                {
                    'id': 7,
                    'question': 'Why is password auditing important?',
                    'type': 'single',
                    'options': ['It is not important', 'To identify weak or compromised passwords', 'To share passwords', 'To ignore security', 'To use simple passwords'],
                    'correct': [1],
                    'explanation': 'Password auditing helps identify weak, reused, or compromised passwords in the system.'
                }
            ]
        },
        12: {
            'id': 12,
            'course_id': 12,
            'title': 'Network Security Fundamentals Quiz',
            'questions': [
                {
                    'id': 1,
                    'question': 'What is a firewall?',
                    'type': 'single',
                    'options': ['A wall made of fire', 'A security barrier controlling network traffic', 'A type of virus', 'A password', 'A backup system'],
                    'correct': [1],
                    'explanation': 'A firewall is a security barrier that controls incoming and outgoing network traffic.'
                },
                {
                    'id': 2,
                    'question': 'Which network security measures are important? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Firewalls', 'Intrusion detection systems', 'Network segmentation', 'VPNs', 'All of the above'],
                    'correct': [4],
                    'explanation': 'All of these measures are important for comprehensive network security.'
                },
                {
                    'id': 3,
                    'question': 'True or False: Open Wi-Fi networks are safe for sensitive activities.',
                    'type': 'single',
                    'options': ['True', 'False'],
                    'correct': [1],
                    'explanation': 'Open Wi-Fi networks are not secure and should not be used for sensitive activities.'
                },
                {
                    'id': 4,
                    'question': 'What is network segmentation?',
                    'type': 'single',
                    'options': ['Dividing network into smaller segments', 'Combining all networks', 'Deleting networks', 'Ignoring networks', 'Sharing networks'],
                    'correct': [0],
                    'explanation': 'Network segmentation divides networks into smaller, isolated segments to limit breach impact.'
                },
                {
                    'id': 5,
                    'question': 'What does a VPN provide? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Encrypted connection', 'Remote access', 'Anonymity', 'Secure browsing', 'All of the above'],
                    'correct': [4],
                    'explanation': 'VPNs provide encrypted connections, remote access, anonymity, and secure browsing.'
                },
                {
                    'id': 6,
                    'question': 'What is an intrusion detection system (IDS)?',
                    'type': 'single',
                    'options': ['A password system', 'A monitoring system that detects suspicious activity', 'A backup tool', 'A firewall only', 'A browser'],
                    'correct': [1],
                    'explanation': 'An IDS monitors network traffic and detects suspicious or malicious activity.'
                },
                {
                    'id': 7,
                    'question': 'How should you secure a home network?',
                    'type': 'single',
                    'options': ['Use default settings', 'Change default passwords and enable encryption', 'Share Wi-Fi password publicly', 'Disable security', 'Ignore updates'],
                    'correct': [1],
                    'explanation': 'Change default passwords, enable WPA3 encryption, and keep router firmware updated.'
                }
            ]
        },
        13: {
            'id': 13,
            'course_id': 13,
            'title': 'Cyber Threat Intelligence Quiz',
            'questions': [
                {
                    'id': 1,
                    'question': 'What is cyber threat intelligence?',
                    'type': 'single',
                    'options': ['Information about cyber threats', 'A type of malware', 'A password', 'A firewall', 'A backup system'],
                    'correct': [0],
                    'explanation': 'Cyber threat intelligence is information about potential or current cyber threats.'
                },
                {
                    'id': 2,
                    'question': 'Who are common threat actors? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Hacktivists', 'Cybercriminals', 'Nation-states', 'Insider threats', 'All of the above'],
                    'correct': [4],
                    'explanation': 'Common threat actors include hacktivists, cybercriminals, nation-states, and insiders.'
                },
                {
                    'id': 3,
                    'question': 'What is an attack vector?',
                    'type': 'single',
                    'options': ['A type of password', 'A path or means by which attackers gain access', 'A backup method', 'A firewall', 'A browser'],
                    'correct': [1],
                    'explanation': 'An attack vector is a path or method attackers use to gain unauthorized access to systems.'
                },
                {
                    'id': 4,
                    'question': 'True or False: Threat intelligence helps organizations prepare for attacks.',
                    'type': 'single',
                    'options': ['True', 'False'],
                    'correct': [0],
                    'explanation': 'Threat intelligence helps organizations understand and prepare for potential attacks.'
                },
                {
                    'id': 5,
                    'question': 'What information does threat intelligence gather? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Tactics and techniques', 'Indicators of compromise', 'Threat actor motivations', 'Attack patterns', 'All of the above'],
                    'correct': [4],
                    'explanation': 'Threat intelligence gathers information about tactics, indicators, motivations, and patterns.'
                },
                {
                    'id': 6,
                    'question': 'What is an indicator of compromise (IOC)?',
                    'type': 'single',
                    'options': ['A password', 'Evidence of a security breach', 'A firewall rule', 'A backup file', 'A browser setting'],
                    'correct': [1],
                    'explanation': 'An IOC is evidence that a security breach has occurred or is occurring.'
                },
                {
                    'id': 7,
                    'question': 'How can organizations use threat intelligence?',
                    'type': 'single',
                    'options': ['Ignore it', 'To improve security defenses and respond to threats', 'To share passwords', 'To disable security', 'To ignore attacks'],
                    'correct': [1],
                    'explanation': 'Organizations use threat intelligence to improve defenses and respond effectively to threats.'
                }
            ]
        },
        14: {
            'id': 14,
            'course_id': 14,
            'title': 'Secure Software Development Quiz',
            'questions': [
                {
                    'id': 1,
                    'question': 'What is secure coding?',
                    'type': 'single',
                    'options': ['Writing code quickly', 'Writing code with security in mind from the start', 'Ignoring security', 'Using weak passwords', 'Sharing code publicly'],
                    'correct': [1],
                    'explanation': 'Secure coding means writing code with security considerations from the beginning.'
                },
                {
                    'id': 2,
                    'question': 'Which are common coding vulnerabilities? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['SQL injection', 'Cross-site scripting (XSS)', 'Buffer overflows', 'Insecure authentication', 'All of the above'],
                    'correct': [4],
                    'explanation': 'All of these are common coding vulnerabilities that developers must prevent.'
                },
                {
                    'id': 3,
                    'question': 'True or False: Security should be added after development is complete.',
                    'type': 'single',
                    'options': ['True', 'False'],
                    'correct': [1],
                    'explanation': 'Security should be integrated throughout the development process, not added at the end.'
                },
                {
                    'id': 4,
                    'question': 'What is input validation?',
                    'type': 'single',
                    'options': ['Ignoring user input', 'Validating and sanitizing all user input', 'Accepting all input', 'Deleting input', 'Sharing input'],
                    'correct': [1],
                    'explanation': 'Input validation checks and sanitizes all user input to prevent injection attacks.'
                },
                {
                    'id': 5,
                    'question': 'Which practices improve code security? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Code reviews', 'Security testing', 'Using secure libraries', 'Regular updates', 'All of the above'],
                    'correct': [4],
                    'explanation': 'All of these practices help improve code security.'
                },
                {
                    'id': 6,
                    'question': 'What is the principle of least privilege?',
                    'type': 'single',
                    'options': ['Giving maximum access', 'Granting only necessary permissions', 'No access control', 'Shared passwords', 'Full admin rights'],
                    'correct': [1],
                    'explanation': 'Least privilege means granting only the minimum permissions necessary for functionality.'
                },
                {
                    'id': 7,
                    'question': 'Why is dependency management important?',
                    'type': 'single',
                    'options': ['It is not important', 'To keep libraries updated and patch vulnerabilities', 'To ignore updates', 'To use old code', 'To share code'],
                    'correct': [1],
                    'explanation': 'Regularly update dependencies to patch known vulnerabilities in third-party libraries.'
                }
            ]
        },
        15: {
            'id': 15,
            'course_id': 15,
            'title': 'Cloud Security Architecture Quiz',
            'questions': [
                {
                    'id': 1,
                    'question': 'What is the shared responsibility model?',
                    'type': 'single',
                    'options': ['Customer handles everything', 'Division of security responsibilities between cloud provider and customer', 'Provider handles everything', 'No responsibility', 'Shared passwords'],
                    'correct': [1],
                    'explanation': 'The shared responsibility model divides security duties between cloud providers and customers.'
                },
                {
                    'id': 2,
                    'question': 'Which are cloud security best practices? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Strong IAM policies', 'Data encryption', 'Network security', 'Compliance monitoring', 'All of the above'],
                    'correct': [4],
                    'explanation': 'All of these are essential cloud security best practices.'
                },
                {
                    'id': 3,
                    'question': 'True or False: Cloud data is automatically encrypted.',
                    'type': 'single',
                    'options': ['True', 'False'],
                    'correct': [1],
                    'explanation': 'Cloud encryption often requires configuration - it is not always automatic.'
                },
                {
                    'id': 4,
                    'question': 'What is IAM in cloud security?',
                    'type': 'single',
                    'options': ['Internet Access Management', 'Identity and Access Management', 'Internal Access Mode', 'Ignoring Access Management', 'Shared Access'],
                    'correct': [1],
                    'explanation': 'IAM (Identity and Access Management) controls who can access cloud resources.'
                },
                {
                    'id': 5,
                    'question': 'What should be encrypted in the cloud? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Data at rest', 'Data in transit', 'Backup data', 'All sensitive data', 'All of the above'],
                    'correct': [4],
                    'explanation': 'Encrypt all sensitive data at rest, in transit, and in backups.'
                },
                {
                    'id': 6,
                    'question': 'What is cloud compliance?',
                    'type': 'single',
                    'options': ['Ignoring regulations', 'Adhering to industry regulations and standards', 'Sharing data', 'No security', 'Weak passwords'],
                    'correct': [1],
                    'explanation': 'Cloud compliance means adhering to industry regulations and security standards.'
                },
                {
                    'id': 7,
                    'question': 'Why is network segmentation important in cloud architecture?',
                    'type': 'single',
                    'options': ['It is not important', 'To isolate resources and limit breach impact', 'To share networks', 'To ignore security', 'To combine everything'],
                    'correct': [1],
                    'explanation': 'Network segmentation isolates resources to limit the impact of security breaches.'
                }
            ]
        },
        16: {
            'id': 16,
            'course_id': 16,
            'title': 'Incident Response Planning Quiz',
            'questions': [
                {
                    'id': 1,
                    'question': 'What is an incident response plan?',
                    'type': 'single',
                    'options': ['No plan needed', 'A structured approach to handle security incidents', 'Ignoring incidents', 'Waiting for problems', 'Sharing passwords'],
                    'correct': [1],
                    'explanation': 'An incident response plan provides a structured approach to handle security incidents.'
                },
                {
                    'id': 2,
                    'question': 'What are the phases of incident response? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Preparation', 'Identification', 'Containment', 'Eradication', 'All phases are important'],
                    'correct': [4],
                    'explanation': 'All phases (preparation, identification, containment, eradication, recovery) are essential.'
                },
                {
                    'id': 3,
                    'question': 'True or False: Incident response should only happen after an incident occurs.',
                    'type': 'single',
                    'options': ['True', 'False'],
                    'correct': [1],
                    'explanation': 'Preparation phase happens before incidents - organizations must prepare in advance.'
                },
                {
                    'id': 4,
                    'question': 'What is the containment phase?',
                    'type': 'single',
                    'options': ['Ignoring the incident', 'Limiting the damage and preventing spread', 'Sharing information', 'Waiting', 'Deleting everything'],
                    'correct': [1],
                    'explanation': 'Containment limits damage and prevents the incident from spreading further.'
                },
                {
                    'id': 5,
                    'question': 'Who should be on an incident response team? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['IT security staff', 'Management', 'Legal counsel', 'Communications team', 'All relevant stakeholders'],
                    'correct': [4],
                    'explanation': 'Include all relevant stakeholders from IT, management, legal, and communications.'
                },
                {
                    'id': 6,
                    'question': 'What should be documented during incident response?',
                    'type': 'single',
                    'options': ['Nothing', 'Everything - actions taken, timelines, evidence', 'Only failures', 'Only successes', 'Random notes'],
                    'correct': [1],
                    'explanation': 'Document everything including actions, timelines, and evidence for analysis and legal purposes.'
                },
                {
                    'id': 7,
                    'question': 'What is the purpose of post-incident analysis?',
                    'type': 'single',
                    'options': ['To blame people', 'To learn and improve security defenses', 'To ignore incidents', 'To share passwords', 'To delete records'],
                    'correct': [1],
                    'explanation': 'Post-incident analysis helps organizations learn from incidents and improve defenses.'
                }
            ]
        },
        17: {
            'id': 17,
            'course_id': 17,
            'title': 'Digital Forensics Basics Quiz',
            'questions': [
                {
                    'id': 1,
                    'question': 'What is digital forensics?',
                    'type': 'single',
                    'options': ['Deleting data', 'Collecting and analyzing digital evidence', 'Ignoring evidence', 'Sharing files', 'Formatting drives'],
                    'correct': [1],
                    'explanation': 'Digital forensics involves collecting, preserving, and analyzing digital evidence.'
                },
                {
                    'id': 2,
                    'question': 'Which principles are important in digital forensics? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Preserve evidence', 'Maintain chain of custody', 'Document everything', 'Use proper tools', 'All of the above'],
                    'correct': [4],
                    'explanation': 'All of these principles are essential for proper digital forensics.'
                },
                {
                    'id': 3,
                    'question': 'True or False: You should modify original evidence during investigation.',
                    'type': 'single',
                    'options': ['True', 'False'],
                    'correct': [1],
                    'explanation': 'Never modify original evidence - work with copies to preserve the original for legal purposes.'
                },
                {
                    'id': 4,
                    'question': 'What is chain of custody?',
                    'type': 'single',
                    'options': ['A type of encryption', 'Documentation of who handled evidence and when', 'Deleting evidence', 'Sharing evidence', 'Ignoring evidence'],
                    'correct': [1],
                    'explanation': 'Chain of custody documents everyone who handled evidence and when, ensuring its integrity.'
                },
                {
                    'id': 5,
                    'question': 'What types of devices can contain digital evidence? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Computers', 'Mobile devices', 'Cloud storage', 'Network logs', 'All of the above'],
                    'correct': [4],
                    'explanation': 'Digital evidence can be found on computers, mobile devices, cloud storage, and network logs.'
                },
                {
                    'id': 6,
                    'question': 'What is the first step in digital forensics?',
                    'type': 'single',
                    'options': ['Delete everything', 'Preserve and secure the evidence', 'Share evidence', 'Modify data', 'Ignore the incident'],
                    'correct': [1],
                    'explanation': 'First step is to preserve and secure evidence to prevent tampering or loss.'
                },
                {
                    'id': 7,
                    'question': 'Why is proper documentation critical in forensics?',
                    'type': 'single',
                    'options': ['It is not important', 'For legal admissibility and investigation accuracy', 'To share information', 'To delete records', 'To ignore details'],
                    'correct': [1],
                    'explanation': 'Proper documentation ensures evidence is legally admissible and investigation is accurate.'
                }
            ]
        },
        18: {
            'id': 18,
            'course_id': 18,
            'title': 'Risk Assessment & Management Quiz',
            'questions': [
                {
                    'id': 1,
                    'question': 'What is cybersecurity risk assessment?',
                    'type': 'single',
                    'options': ['Ignoring risks', 'Identifying and analyzing potential security risks', 'Sharing passwords', 'Deleting data', 'No security'],
                    'correct': [1],
                    'explanation': 'Risk assessment identifies and analyzes potential security risks to an organization.'
                },
                {
                    'id': 2,
                    'question': 'What factors determine risk? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Threat likelihood', 'Vulnerability impact', 'Asset value', 'Existing controls', 'All of the above'],
                    'correct': [4],
                    'explanation': 'Risk is determined by threat likelihood, impact, asset value, and existing controls.'
                },
                {
                    'id': 3,
                    'question': 'True or False: All risks can be completely eliminated.',
                    'type': 'single',
                    'options': ['True', 'False'],
                    'correct': [1],
                    'explanation': 'Not all risks can be eliminated - some must be accepted, mitigated, or transferred.'
                },
                {
                    'id': 4,
                    'question': 'What is risk mitigation?',
                    'type': 'single',
                    'options': ['Ignoring risks', 'Reducing risk through security measures', 'Increasing risks', 'Sharing risks', 'Deleting assets'],
                    'correct': [1],
                    'explanation': 'Risk mitigation reduces risk through implementing security controls and measures.'
                },
                {
                    'id': 5,
                    'question': 'How should risks be prioritized? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['By likelihood', 'By impact', 'By cost to mitigate', 'By business value', 'All factors should be considered'],
                    'correct': [4],
                    'explanation': 'Prioritize risks by considering likelihood, impact, cost, and business value.'
                },
                {
                    'id': 6,
                    'question': 'What is a risk register?',
                    'type': 'single',
                    'options': ['A password list', 'A document tracking identified risks and responses', 'A backup file', 'A firewall rule', 'A browser setting'],
                    'correct': [1],
                    'explanation': 'A risk register documents all identified risks, their assessment, and planned responses.'
                },
                {
                    'id': 7,
                    'question': 'How often should risk assessments be conducted?',
                    'type': 'single',
                    'options': ['Never', 'Once', 'Regularly and when significant changes occur', 'Only when problems arise', 'Randomly'],
                    'correct': [2],
                    'explanation': 'Conduct risk assessments regularly and whenever significant changes occur in the environment.'
                }
            ]
        },
        19: {
            'id': 19,
            'course_id': 19,
            'title': 'Compliance & Regulations Quiz',
            'questions': [
                {
                    'id': 1,
                    'question': 'What is cybersecurity compliance?',
                    'type': 'single',
                    'options': ['Ignoring regulations', 'Adhering to cybersecurity regulations and standards', 'Sharing data', 'No security', 'Weak passwords'],
                    'correct': [1],
                    'explanation': 'Compliance means adhering to cybersecurity regulations, standards, and frameworks.'
                },
                {
                    'id': 2,
                    'question': 'Which are common compliance frameworks? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['GDPR', 'HIPAA', 'PCI DSS', 'ISO 27001', 'All of the above'],
                    'correct': [4],
                    'explanation': 'Common frameworks include GDPR, HIPAA, PCI DSS, and ISO 27001.'
                },
                {
                    'id': 3,
                    'question': 'True or False: Compliance and security are the same thing.',
                    'type': 'single',
                    'options': ['True', 'False'],
                    'correct': [1],
                    'explanation': 'Compliance ensures you meet regulations, but good security goes beyond minimum compliance.'
                },
                {
                    'id': 4,
                    'question': 'What is GDPR?',
                    'type': 'single',
                    'options': ['A password standard', 'General Data Protection Regulation for EU data privacy', 'A firewall', 'A backup method', 'A browser'],
                    'correct': [1],
                    'explanation': 'GDPR is the General Data Protection Regulation protecting EU citizens\' data privacy.'
                },
                {
                    'id': 5,
                    'question': 'What does compliance require? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Documentation', 'Security controls', 'Regular audits', 'Incident reporting', 'All of the above'],
                    'correct': [4],
                    'explanation': 'Compliance requires documentation, controls, audits, and incident reporting.'
                },
                {
                    'id': 6,
                    'question': 'What happens if organizations fail to comply?',
                    'type': 'single',
                    'options': ['Nothing', 'Fines, legal penalties, and reputation damage', 'Rewards', 'Free services', 'No consequences'],
                    'correct': [1],
                    'explanation': 'Non-compliance can result in significant fines, legal penalties, and reputation damage.'
                },
                {
                    'id': 7,
                    'question': 'Who is responsible for compliance?',
                    'type': 'single',
                    'options': ['Only IT department', 'The entire organization', 'Only management', 'Only security team', 'No one'],
                    'correct': [1],
                    'explanation': 'Compliance is everyone\'s responsibility, though specific roles have defined duties.'
                }
            ]
        },
        20: {
            'id': 20,
            'course_id': 20,
            'title': 'Security Awareness Training Quiz',
            'questions': [
                {
                    'id': 1,
                    'question': 'What is security awareness training?',
                    'type': 'single',
                    'options': ['Teaching employees about cybersecurity threats', 'Ignoring security', 'Sharing passwords', 'Deleting data', 'No training'],
                    'correct': [0],
                    'explanation': 'Security awareness training educates employees about cybersecurity threats and best practices.'
                },
                {
                    'id': 2,
                    'question': 'Why is security awareness training important? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Reduces human error', 'Prevents phishing attacks', 'Creates security culture', 'Compliance requirement', 'All of the above'],
                    'correct': [4],
                    'explanation': 'Training reduces errors, prevents attacks, builds security culture, and meets compliance needs.'
                },
                {
                    'id': 3,
                    'question': 'True or False: Security training should be a one-time event.',
                    'type': 'single',
                    'options': ['True', 'False'],
                    'correct': [1],
                    'explanation': 'Security training should be ongoing and regular to address evolving threats.'
                },
                {
                    'id': 4,
                    'question': 'What topics should security training cover?',
                    'type': 'single',
                    'options': ['Only passwords', 'Phishing, passwords, social engineering, and incident reporting', 'Nothing specific', 'Only technical topics', 'Only management topics'],
                    'correct': [1],
                    'explanation': 'Training should cover phishing, passwords, social engineering, and how to report incidents.'
                },
                {
                    'id': 5,
                    'question': 'How can training effectiveness be measured? (Select all that apply)',
                    'type': 'multiple',
                    'options': ['Phishing simulation results', 'Quiz scores', 'Incident reduction', 'Employee feedback', 'All of the above'],
                    'correct': [4],
                    'explanation': 'Measure effectiveness through simulations, quizzes, incident metrics, and feedback.'
                },
                {
                    'id': 6,
                    'question': 'What is phishing simulation?',
                    'type': 'single',
                    'options': ['Real attacks', 'Controlled fake phishing emails to test employees', 'Sharing emails', 'Deleting emails', 'Ignoring emails'],
                    'correct': [1],
                    'explanation': 'Phishing simulations use controlled fake emails to test and train employees safely.'
                },
                {
                    'id': 7,
                    'question': 'Who should receive security awareness training?',
                    'type': 'single',
                    'options': ['Only IT staff', 'All employees', 'Only management', 'Only new hires', 'No one'],
                    'correct': [1],
                    'explanation': 'All employees should receive security awareness training as everyone is a potential target.'
                }
            ]
        }
    }

@app.route('/quizzes')
@login_required
def quizzes():
    """Display all quizzes"""
    page = request.args.get('page', 1, type=int)
    quizzes_per_page = 10
    
    quiz_data = get_quiz_data()
    all_quizzes = []
    
    # Create quiz list from quiz data
    for quiz_id, quiz in quiz_data.items():
        all_quizzes.append({
            'id': quiz_id,
            'title': quiz['title'],
            'course_id': quiz['course_id']
        })
    
    # Get user's quiz scores
    user_email = session.get('user_email')
    quiz_scores = USERS[user_email]['quiz_scores'] if user_email in USERS else {}
    
    # Add completion status and medal to each quiz
    for quiz in all_quizzes:
        if quiz['id'] in quiz_scores:
            score_data = quiz_scores[quiz['id']]
            quiz['completed'] = score_data.get('passed', False)
            quiz['score'] = score_data.get('score', 0)
            quiz['medal'] = get_medal(quiz['score'])
        else:
            quiz['completed'] = False
            quiz['score'] = 0
            quiz['medal'] = None
    
    # Pagination
    total_quizzes = len(all_quizzes)
    total_pages = (total_quizzes + quizzes_per_page - 1) // quizzes_per_page
    start_idx = (page - 1) * quizzes_per_page
    end_idx = start_idx + quizzes_per_page
    quizzes_list = all_quizzes[start_idx:end_idx]
    
    return render_template('quizzes.html',
                         quizzes=quizzes_list,
                         current_page=page,
                         total_pages=total_pages)

def get_medal(score):
    """Returns medal type based on score"""
    if score == 7:
        return 'gold'
    elif score == 6:
        return 'silver'
    elif score >= 5:
        return 'bronze'
    return None

@app.route('/quiz/<int:quiz_id>')
@login_required
def quiz_detail(quiz_id):
    """Display quiz question"""
    question_num = request.args.get('q', 1, type=int)
    quiz_data = get_quiz_data()
    
    quiz = quiz_data.get(quiz_id)
    if not quiz:
        return "Quiz not found", 404
    
    if question_num < 1 or question_num > len(quiz['questions']):
        return redirect(url_for('quiz_detail', quiz_id=quiz_id, q=1))
    
    question = quiz['questions'][question_num - 1]
    
    # Get user's previous answers
    user_email = session.get('user_email')
    session_key = f'quiz_{quiz_id}_answers'
    user_answers = session.get(session_key, {})
    
    return render_template('quiz_question.html',
                         quiz=quiz,
                         question=question,
                         question_num=question_num,
                         total_questions=len(quiz['questions']),
                         user_answer=user_answers.get(str(question['id'])))

@app.route('/quiz/<int:quiz_id>/submit', methods=['POST'])
@login_required
def submit_quiz_answer(quiz_id):
    """Submit answer for a quiz question"""
    if not request.is_json:
        return jsonify({'error': 'Request must be JSON'}), 400
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    question_id = data.get('question_id')
    if question_id is None:
        return jsonify({'error': 'question_id is required'}), 400
    
    # Convert to int if it's a string
    try:
        question_id = int(question_id)
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid question_id format'}), 400
    
    answer = data.get('answer')  # Can be single int or list of ints
    if answer is None:
        return jsonify({'error': 'answer is required'}), 400
    
    quiz_data = get_quiz_data()
    quiz = quiz_data.get(quiz_id)
    if not quiz:
        return jsonify({'error': 'Quiz not found'}), 404
    
    question = next((q for q in quiz['questions'] if q['id'] == question_id), None)
    if not question:
        return jsonify({'error': f'Question {question_id} not found in quiz {quiz_id}'}), 404
    
    # Store answer in session
    user_email = session.get('user_email')
    session_key = f'quiz_{quiz_id}_answers'
    if session_key not in session:
        session[session_key] = {}
    session[session_key][str(question_id)] = answer
    session.modified = True
    
    # Check if answer is correct
    user_answer = set(answer) if isinstance(answer, list) else {answer}
    correct_answer = set(question['correct'])
    is_correct = user_answer == correct_answer
    
    return jsonify({
        'correct': is_correct,
        'correct_answers': question['correct'],
        'explanation': question.get('explanation', '')
    })

@app.route('/quiz/<int:quiz_id>/results')
@login_required
def quiz_results(quiz_id):
    """Display quiz results"""
    quiz_data = get_quiz_data()
    quiz = quiz_data.get(quiz_id)
    if not quiz:
        return "Quiz not found", 404
    
    # Get user's answers from session
    user_email = session.get('user_email')
    session_key = f'quiz_{quiz_id}_answers'
    user_answers = session.get(session_key, {})
    
    # Calculate score
    score = 0
    results = []
    for question in quiz['questions']:
        user_answer = user_answers.get(str(question['id']))
        user_answer_set = set(user_answer) if isinstance(user_answer, list) else {user_answer} if user_answer is not None else set()
        correct_answer_set = set(question['correct'])
        is_correct = user_answer_set == correct_answer_set
        
        if is_correct:
            score += 1
        
        results.append({
            'question': question,
            'user_answer': user_answer,
            'correct': is_correct
        })
    
    passed = score >= 5
    
    # Save score to user account
    if user_email in USERS:
        if 'quiz_scores' not in USERS[user_email]:
            USERS[user_email]['quiz_scores'] = {}
        USERS[user_email]['quiz_scores'][quiz_id] = {
            'score': score,
            'total': len(quiz['questions']),
            'passed': passed
        }
    
    # Clear session answers
    session.pop(session_key, None)
    
    medal = get_medal(score)
    
    return render_template('quiz_results.html',
                         quiz=quiz,
                         results=results,
                         score=score,
                         total=len(quiz['questions']),
                         passed=passed,
                         medal=medal)

if __name__ == '__main__':
    app.run(debug=True)
