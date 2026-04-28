# 🐘 Hadoop HDFS Dashboard

A live web dashboard to monitor and manage your **Hadoop HDFS** cluster — built with Flask (Python) + HTML/CSS/JS.

---

## ✅ Requirements

Make sure these are installed on your Ubuntu machine:

- Python 3.x
- pip
- Hadoop 3.x (running in pseudo-distributed or full mode)
- Java 11

---

## ⚡ Quick Setup

### Step 1 — Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd YOUR_REPO
```

### Step 2 — Install Python dependencies

```bash
pip install flask flask-cors
```

### Step 3 — Make sure Hadoop is running

```bash
start-dfs.sh
start-yarn.sh

# Verify
jps
```

You should see: `NameNode`, `DataNode`, `ResourceManager`, `NodeManager`

### Step 4 — Run the Flask backend

```bash
python3 app.py
```

### Step 5 — Open in browser

```
http://localhost:5000
```

---

## 📁 Project Structure

```
hadoop-dashboard/
├── app.py        ← Flask backend (connects to HDFS)
├── index.html    ← Frontend dashboard
└── README.md
```

---

## 🔌 API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Serve the dashboard |
| `/files` | GET | List all HDFS files |
| `/view?path=` | GET | View file content |
| `/create` | POST | Create new file in HDFS |
| `/download?path=&name=` | GET | Download file |
| `/delete?path=` | POST | Delete file from HDFS |
| `/stats` | GET | Get cluster stats |

---

## ⚙️ Environment

Tested on:
- Ubuntu 22.04
- Hadoop 3.3.6
- Python 3.10
- Flask 3.x

---

## 🙋 Troubleshooting

**HDFS not connecting?**
```bash
# Check Hadoop environment variables
echo $HADOOP_HOME
hadoop version
```

**Port already in use?**
```bash
python3 app.py --port 5001
```
or change `port=5000` in `app.py`
