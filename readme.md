# StyleMate – AI Clothing Combination Generator

## 1. Project Description

StyleMate is a smart clothing combination recommendation system that helps users choose matching outfits based on clothing colors, occasions, and personal style.

Users can upload pictures of their clothes, store them in a digital wardrobe, and get outfit recommendations.

## 2. Objectives

- Help users select matching clothes.
- Recommend outfits based on color combinations.
- Suggest outfits for different occasions.
- Maintain a digital wardrobe.
- Save time when choosing daily outfits.

## 3. Technologies Used

- **Frontend:** Streamlit
- **Programming Language:** Python
- **Database:** SQLite
- **Image Processing:** Pillow (PIL)
- **Data Handling:** Pandas and NumPy

## 4. Features

1. User Registration and Login
2. Upload Clothing Images
3. Automatic Dominant Color Detection
4. Digital Wardrobe Management
5. Color Matching Recommendations
6. Occasion-Based Outfit Suggestions
7. Style-Based Outfit Suggestions
8. Delete Clothing Items

## 5. Project Structure

```text
Ai cloth/
│
├── app.py
├── database.py
├── recommendation.py
├── image_processing.py
├── requirements.txt
├── README.md
│
└── data/
    └── wardrobe/
```

## 6. Installation and Setup

### Step 1: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 2: Activate the Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Run the Application

```bash
streamlit run app.py
```

## 7. How It Works

1. Register or log in to StyleMate.
2. Upload clothing images.
3. Select the clothing category, occasion, and style.
4. The system detects the dominant color.
5. Uploaded clothes are stored in the digital wardrobe.
6. Select an occasion and style to generate outfit combinations.
7. View the recommended outfits.

## 8. Future Enhancements

- AI-based clothing category detection.
- Advanced fashion recommendation system.
- Weather-based outfit suggestions.
- Shopping recommendations.
- Mobile application support.

## 9. Conclusion

StyleMate makes outfit selection easier by combining image processing, color matching, and personalized clothing recommendations. It provides a simple digital wardrobe and helps users choose suitable outfits for different occasions.
