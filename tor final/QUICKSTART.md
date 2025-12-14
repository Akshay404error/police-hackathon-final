# KANDARI - Quick Start Commands

## Run the System

### Terminal 1: Start API Server
```bash
cd "d:\tor final"
python start_api.py
```

### Terminal 2: Start Dashboard
```bash
cd "d:\tor final"
streamlit run main.py
```

### Browser
```
http://localhost:8502
```

---

## Populate Database (First Time Only)

```bash
python add_sample_data.py
```

---

## Add Your Custom IP (Optional)

```bash
python add_custom_ip.py
```

---

## Test Investigation

**Use IP:** `172.16.29.159` (Akshay D)  
**Or:** `192.168.0.0` (Sample)

---

## Stop the System

Press `Ctrl+C` in both terminals

---

## That's It!

System ready at: **http://localhost:8502**
