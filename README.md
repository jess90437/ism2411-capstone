# ISM2411 Capstone Project: Marketing Campaign CTR vs. Conversion Analysis

**Author:** Jesse Brener  
**Course:** ISM2411 — Data Analytics & Visualization  

---

## Video Presentation

[![Watch the Capstone Presentation](https://img.youtube.com/vi/rs58qIKQPF4/0.jpg)](https://youtu.be/rs58qIKQPF4)

> **Video Link:** [Watch Presentation on YouTube](https://youtu.be/rs58qIKQPF4)

---

## Project Overview

This capstone project analyzes digital marketing campaign performance—specifically examining the relationship between **Click-Through Rate (CTR)**, **Conversion Rate**, spend efficiency, and audience engagement across campaign channels. The analysis combines exploratory data cleaning, statistical comparison, and visual storytelling to identify high-performing segments and actionable budget allocation opportunities.

### Key Findings
* **CTR vs. Conversion Disconnect:** High click-through rates do not automatically translate into high conversion rates across all channels, highlighting the importance of post-click landing page alignment and audience intent.
* **Channel Performance Differences:** Certain acquisition channels deliver stronger downstream conversion efficiency despite lower initial click volume.
* **Optimization Recommendations:** Reallocating budget toward high-converting segments and refining creative targeting on high-CTR/low-conversion campaigns improves overall return on ad spend.

---

## Repository Structure

```text
├── README.md                                     # Project documentation and overview
├── capstone_jessebrener.py                       # Main Python script for data cleaning, analysis, and chart generation
├── ISM2411 Capstone_Marketing Analysis.pdf     # Written capstone executive report
├── data/                                         # Raw and/or cleaned campaign datasets (.csv)
└── charts/                                       # Exported data visualizations (.png)
```

---

## How to Run the Analysis

### 1. Prerequisites
Ensure you have **Python 3.9+** installed along with the required data analysis and visualization libraries:

```bash
pip install pandas numpy matplotlib seaborn
```

### 2. Clone the Repository
```bash
git clone https://github.com/jess90437/ism2411-capstone.git
cd ism2411-capstone
```

### 3. Execute the Script
Run the main analysis script from the repository root so relative paths to `data/` and `charts/` resolve properly:

```bash
python capstone_jessebrener.py
```

---

## Data Source
* **Dataset:** capstone_marketing.csv / ISM2411 course materials
* **Location:** Stored in the `data/` directory.
