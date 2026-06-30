# CyberLearn - Online Cybersecurity Training Platform

A modern, responsive landing page for an online learning platform focused on cybersecurity training. Built with Flask backend and modern frontend technologies.

## Features

- **Responsive Design**: Mobile-first approach with Tailwind CSS
- **Course Grid**: Responsive grid layout (1-5 columns based on screen size)
- **Interactive Cards**: Hover effects and clickable course tiles
- **Modern UI**: Professional, techy design with dark theme
- **Accessibility**: Semantic HTML and keyboard navigation support
- **Ready for Extension**: Clear placeholders for authentication and database integration

## Project Structure

```
curone/
├── app.py                 # Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── templates/
│   ├── base.html         # Base template with navigation
│   └── index.html        # Landing page with course grid
└── static/
    ├── css/
    │   └── styles.css    # Custom styles and responsive grid
    ├── js/
    │   └── main.js       # Interactive functionality
    └── images/
        └── placeholder.png # Course image placeholders
```

## Quick Start

### 1. Create Virtual Environment
```bash
python -m venv venv
```

### 2. Activate Virtual Environment
**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Application
```bash
python app.py
```

The application will be available at `http://localhost:5000`

## Customization

### Adding Course Images
1. Replace `static/images/placeholder.png` with actual course images
2. Update the `image` field in the courses list in `app.py`
3. Recommended image size: 400x400px (will be automatically resized to square)

### Adding More Courses
Edit the `courses` list in `app.py` to add more course data:
```python
courses = [
    {
        'id': 6,
        'title': 'Your New Course',
        'image': 'your-image.png',
        'description': 'Course description here'
    },
    # ... existing courses
]
```

## Future Enhancements

The codebase includes clear placeholders for:
- **Database Integration**: SQLAlchemy models and queries
- **User Authentication**: Login/registration system
- **Course Detail Pages**: Individual course pages
- **User Dashboard**: Progress tracking and course management

## Technologies Used

- **Backend**: Flask (Python)
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Styling**: Tailwind CSS (CDN) + Custom CSS
- **Fonts**: Google Fonts (Inter)
- **Responsive Design**: CSS Grid + Flexbox

## Browser Support

- Chrome 60+
- Firefox 60+
- Safari 12+
- Edge 79+

## License

This project is for educational purposes. Feel free to use and modify as needed.
