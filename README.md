📊 Instagram Case Study

This project analyzes Instagram data exported via the official Instagram Data Download tool and builds a simple dashboard in Power BI.  

 🔎 Project Workflow
1. Export your Instagram data (JSON format) from the Meta Privacy Center.
  
2. Place the extracted files inside the `ig_outputs/` folder.  

3. Run the Python script to process data:  

4. The script outputs insights such as:

   Followers count
   Following count
   Who doesn’t follow you back
   Who you don’t follow back
   Total likes and comments

5. Load the processed data into Power BI for visualization.

   File: instagramcasestudy.pbix

 📂 Project Structure

     Instagram_case_study/
    │
    ├── ig_outputs/                 Instagram exported data (JSON files)
    ├── analyze_instagram.py        Python script for analysis
    ├── instagramcasestudy.pbix     Power BI dashboard
    └── README.md                   Project documentation

 ⚙️ Tech Stack

     Python (data extraction & summary)
     `json`, `os` (and optionally `pandas`)
     Power BI** (visualizations and dashboard)

 🚀 Future Improvements

     Add Matplotlib/Seaborn plots directly from Python
     Automate Power BI data refresh from the script
     Deploy insights on a web dashboard

 ✅ How to Use

    Clone this repo or download the code.
    Replace the sample `ig_outputs` folder with your own Instagram export.
    Run the script, then open the Power BI file to explore insights.

📌 Author
    NAME: M. YAVANIKA
    Email: yavanikamadduri@gmail.com

Made with ❤️ as a personal case study project.

