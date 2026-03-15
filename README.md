# YouTube Transcript QA App
### Ask questions about any YouTube video — answered strictly from its transcript.

---

## What This App Does

You give it a YouTube video link, and you can ask it any question about the video. It will only answer based on what was actually said in the video — it won't make anything up or use outside knowledge.

---

## Before You Start

You will need to install a few things on your computer before running the project. Follow each step carefully.

---

## Step 1 — Install Python

1. Go to **https://www.python.org/downloads/**
2. Click the big yellow **"Download Python"** button
3. Run the installer
4. ⚠️ **Important:** On the first screen of the installer, check the box that says **"Add Python to PATH"** before clicking Install
5. Click **Install Now** and wait for it to finish

To confirm it worked, open the **Command Prompt** (press `Windows key + R`, type `cmd`, press Enter) and type:
```
py --version
```
It should print something like `Python 3.11.x`. If it does, you're good.

---

## Step 2 — Install Git

1. Go to **https://git-scm.com/downloads**
2. Click **Download for Windows**
3. Run the installer and click **Next** through all the steps — the default options are fine
4. Click **Install** and wait for it to finish

---

## Step 3 — Install Visual Studio Code

1. Go to **https://code.visualstudio.com/**
2. Click **Download for Windows**
3. Run the installer and follow the steps
4. Once installed, open VSCode

---

## Step 4 — Install the Jupyter Extension in VSCode

1. Open VSCode
2. On the left sidebar, click the **Extensions** icon (it looks like 4 squares)
3. In the search bar type **Jupyter**
4. Click the one made by **Microsoft** and click **Install**

---

## Step 5 — Get the Project from GitHub

1. Open VSCode
2. Press `` Ctrl + ` `` (that's the backtick key, next to the `1` key) to open the terminal
3. In the terminal, type these commands one by one, pressing Enter after each:

```
cd Desktop
git clone https://github.com/YOUR_FRIEND_USERNAME/YOUR_REPO_NAME.git
cd YOUR_REPO_NAME
code .
```

> ⚠️ Replace `YOUR_FRIEND_USERNAME` and `YOUR_REPO_NAME` with the actual GitHub link your friend gives you.

VSCode will reopen with the project folder loaded.

---

## Step 6 — Get a Gemini API Key (Free)

The app uses Google's Gemini AI. You need a free API key to use it.

1. Go to **https://aistudio.google.com**
2. Sign in with your Google account
3. Click **"Get API Key"** in the top left
4. Click **"Create API key"**
5. Copy the key — it looks like a long string of random letters and numbers

---

## Step 7 — Create the `.env` File

This file stores your API key privately so it doesn't get shared publicly.

1. In VSCode, look at the left sidebar (the file explorer)
2. Click the **New File** icon and name it exactly: `.env`
3. Inside that file, type:

```
GOOGLE_API_KEY=paste_your_key_here
```

Replace `paste_your_key_here` with the key you copied in Step 6. No quotes, no spaces around the `=`.

4. Save the file (`Ctrl + S`)

---

## Step 8 — Set Up the Python Environment

In the VSCode terminal, type these commands one by one:

**Create the virtual environment:**
```
py -m venv .venv
```

**Activate it:**
```
.venv\Scripts\activate
```

You should see `(.venv)` appear at the start of the terminal line. That means it's active.

**Install all required packages:**
```
pip install -r requirements.txt
```

This will take a few minutes. Wait for it to finish completely.

**Register the environment for Jupyter:**
```
py -m ipykernel install --user --name=.venv --display-name "Python (.venv)"
```

---

## Step 9 — Open the Notebook

1. In the VSCode file explorer on the left, click on **`main.ipynb`**
2. It will open as a notebook with cells
3. In the **top right corner** of the notebook, click **"Select Kernel"**
4. Choose **"Python (.venv)"** from the list

---

## Step 10 — Run the App

The notebook is divided into cells. You run them one by one from top to bottom.

To run a cell, click on it and press **`Shift + Enter`**.

Run all cells in order from top to bottom. The last cell is where you ask your question:

```python
ask("What is the video about?")
```

You can change the text inside the quotes to any question you want to ask about the video.

---

## How to Change the YouTube Video

Find this line in **Cell 2**:

```python
youtube_url = "https://www.youtube.com/watch?v=XXXXXXXXXXX"
```

Replace the URL with any YouTube video link you want. Then re-run all cells from Cell 2 downward.

> ⚠️ Make sure the video has subtitles/captions enabled. Most educational videos, talks, and tutorials do. If you get a "transcript not found" error, try a different video.

---

## Troubleshooting

**"API key loaded: False"**
Your `.env` file is missing or the key name is wrong. Make sure it says exactly `GOOGLE_API_KEY=your_key` with no spaces.

**"No transcript found"**
The YouTube video doesn't have captions. Try a different video.

**"ModuleNotFoundError"**
A package didn't install correctly. Make sure `(.venv)` is showing in your terminal and re-run `pip install -r requirements.txt`.

**Kernel says "Python 3.x" instead of "Python (.venv)"**
Click the kernel name in the top right of the notebook and switch it to **Python (.venv)**.

---

## You're Done! 🎉

If everything worked, you should be getting answers from the video transcript. Try asking specific questions about things mentioned in the video — and try asking something the video never talked about to see it say *"I couldn't find that in the transcript."*