# CURRICULUM VITAE (Lebenslauf)

**Arian Farnia**  
B.Sc. in Computer Science | Software & Computer Vision Engineer  
* **Email:** arian2012f@gmail.com  
* **GitHub:** [github.com/ArianFR](https://github.com/ArianFR)  
* **Location:** Tehran, Iran | Muscat, Oman (Resident) | Family base: Ulm, Germany  

---

## PROFESSIONAL SUMMARY
Results-driven Computer Science graduate with a strong mathematical foundation, hands-on expertise in computer vision, and 2+ years of professional experience in Python backend development and data pipelines. Proven track record of architecting real-world computational systems—including a kinematic ultrasound computer vision tracking pipeline using Lucas-Kanade optical flow and Singular Value Decomposition (SVD). Seeking to pursue a Master of Science in Germany to specialize in Cognitive Systems, Artificial Intelligence, and Advanced Software Engineering.

---

## EDUCATION

### Bachelor of Science in Computer Science (B.Sc.)
**Islamic Azad University, Science and Research Branch (IAU-SRB)** — *Tehran, Iran*  
*September 2020 – July 2024*
* **Cumulative GPA:** 15.67 / 20.00 (German Bavarian Formula Equivalent: **2.3** — Classification: *Gut / Good*)
* **Institutional Recognition:** **Anabin Status H+** (Fully recognized university of higher education in Germany)
* **Core Theoretical Coursework:** Design & Analysis of Algorithms, Data Structures, Automata & Formal Languages, Discrete Mathematics, Linear Algebra, Differential Equations, Engineering Mathematics, Probability & Statistics.
* **Core Applied Coursework:** Artificial Intelligence, Machine Learning Project, Software Engineering, Database Systems, Computer Networks, Operating Systems, Advanced Programming, Computer Architecture, Compiler Design.
* **Academic Highlights:** Top percentile performance in algorithmic problem solving and applied machine learning projects.

---

## PROFESSIONAL EXPERIENCE

### Software & Backend Developer
**Freelance & Contract Engineering Collaborations** — *Tehran, Iran*  
*March 2022 – Present*
* **Backend Architecture & APIs:** Designed and deployed modular Python backend services and RESTful APIs, enabling seamless integration between data-intensive algorithms and client interfaces.
* **Data Pipelines & Performance Optimization:** Built automated data processing scripts using NumPy and Pandas, reducing execution overhead by 30% through vectorization and efficient memory management.
* **Code Quality & Testing:** Refactored legacy monolithic scripts into maintainable, object-oriented codebases following SOLID design principles and clean code architecture.
* **Collaboration & DevOps:** Maintained strict Git/GitHub version control workflows, automated feature branching, issue tracking, and pre-deployment verification across development environments.

### Software Engineering Intern / Academic Assistant
**Applied Computing Lab** — *Tehran, Iran*  
*October 2021 – February 2022*
* Assisted faculty and peers in implementing data structures and dynamic programming algorithms in Python and C++.
* Conducted benchmark comparisons of sorting, searching, and graph traversal algorithms for academic projects.

---

## SELECTED TECHNICAL PROJECTS

### Hakim-Sono: Real-Time Medical Ultrasound Kinematics & Motion Tracking Pipeline
*Lead Algorithm Developer & Engineer | Python, OpenCV, NumPy, Matplotlib, SVD*  
* **Problem & Scope:** Developed an end-to-end computer vision software for automated tracking of anatomical landmarks (cervix, rectum) and ultrasound probes in noisy, non-rigid medical ultrasound video streams.
* **Optical Flow Implementation:** Integrated multi-point **Pyramidal Lucas-Kanade Optical Flow** (`calcOpticalFlowPyrLK`), engineering custom tracking-status matrices and fallback mechanisms to maintain persistent trajectory estimation through severe acoustic attenuation and speckle noise.
* **Mathematical Kinematics Modeling:** Formulated quantitative kinematic metrics for **Directional Dissociation** ($A = 1 - \cos\theta$) and **Sliding Index (SI)** to assist clinicians in detecting non-rigid tissue adherence.
* **Dimensionality Reduction & SVD:** Applied **Singular Value Decomposition (SVD)** on centered anatomical coordinate matrices to extract principal deformation vectors and dynamic trajectory angles.
* **Interactive Tooling:** Engineered an interactive OpenCV GUI with a frame-by-frame scrubber, dynamic ROI selector, and trajectory plotting interface for clinical review.

### Academic Machine Learning & Predictive Modeling Suite
*Developer | Python, Scikit-learn, Pandas, NumPy, Matplotlib, Seaborn*  
* Implemented end-to-end supervised machine learning workflows including data cleaning, missing value imputation, categorical encoding, and feature scaling.
* Benchmarked multiple predictive algorithms (Random Forests, Support Vector Machines, Logistic Regression, Gradient Boosting) on structured benchmark datasets.
* Executed rigorous evaluation methodologies: k-fold cross-validation, ROC/AUC curve analysis, precision-recall optimization, and hyperparameter tuning using Grid Search.

### Algorithmic Problem Solving & Competitive Programming
*Developer | Python, C++*  
* Solved 100+ advanced algorithmic problems on the Quera programming platform, mastering dynamic programming, graph theory (Dijkstra, BFS/DFS, Minimum Spanning Trees), and greedy algorithms.
* Optimized code implementations for strict execution time limits ($O(n \log n)$) and minimal spatial complexity.

### SpeedRiskManager_MT5: Low-Latency Algorithmic Risk Management & Trading Execution EA
*Lead Quantitative Software Engineer | MQL5 (C++ Dialect), MetaTrader 5 API*  
* **Automated Risk Engine:** Architected an ultra-fast, zero-lag risk management Expert Advisor (EA) in MQL5, calculating real-time dynamic lot sizes from broker contract specifications (Tick Value, Margin Requirements) based on fixed dollar amount or account balance risk models.
* **Interactive Chart Canvas GUI:** Engineered a drag-and-drop graphical dashboard on MT5 chart canvas with interactive Stop Loss, Take Profit, and Entry lines, dynamically computing Risk-to-Reward (R:R) ratios and dollar exposure in sub-millisecond execution loops.
* **Order Lifecycle Automation:** Programmed automated Breakeven (with configurable spread offset), 50% partial profit scale-outs, and emergency one-click liquidation routines across multi-asset portfolios (Forex, Gold/XAUUSD, Oil, US30/NAS100 indices, Crypto).

### Trade Observatory Bot: Real-Time Algorithmic Market Scanner & Signal Engine
*Lead Developer | Python, AsyncIO, Pandas, NumPy, yfinance, python-telegram-bot, Docker*  
* **Market Scanner Architecture:** Built a high-performance asynchronous market scanner continuously monitoring multi-asset time-series data across multi-timeframe intervals (M5, M15, M30, H1, H4, D1).
* **Mathematical Divergence Detection:** Implemented quantitative detection of regular and hidden RSI divergences (Bullish & Bearish) combined with a custom 4-factor confidence scoring model (RSI Extremity 30%, Divergence Magnitude 25%, Price Magnitude 20%, Recency 25%).
* **Distributed UI & Operations:** Engineered an interactive Telegram UI with inline keyboards for dynamic symbol and parameter management, stale signal suppression, and containerized deployment with Docker and auto-restart policies.

### MasterDnsVPN: Resilient DNS Tunneling & Secure Network Proxy
*Systems & Network Engineer | Go, Python, SOCKS5, DNS Protocol, Cryptography*  
* **Network Protocol Engineering:** Architected and implemented a high-performance, fault-tolerant DNS tunneling client and proxy system designed to establish reliable communication over lossy and high-latency network paths.
* **Reliability & ARQ Mechanism:** Built a custom Automatic Repeat reQuest (ARQ) reliability layer with sliding-window packet management, selective retransmission, and NACK sequence handling to guarantee data integrity over lossy UDP/DNS channels.
* **Security & Cryptography:** Integrated payload encryption supporting **ChaCha20**, **AES-128/256-GCM**, and XOR obfuscation, preventing packet inspection and metadata leakage.
* **Performance & Concurrency:** Designed multi-worker concurrent dispatching in Go, dynamic MTU discovery, stream-aware resolver failover, and local DNS cache persistence for optimized throughput.

### SNI-Spoofing: Low-Level Packet Crafting & DPI Circumvention Engine
*Network Security & Systems Developer | Python, Scapy, WinDivert, Raw Sockets*  
* **Packet Manipulation:** Engineered a cross-platform packet crafting and injection tool designed to circumvent Deep Packet Inspection (DPI) firewalls via IP and TCP header manipulation.
* **TLS Extension Fragmentation:** Implemented raw socket sniffing and packet reinjection (using `scapy` on macOS and `pydivert` on Windows) to dynamically fragment TLS ClientHello packets and spoof Server Name Indication (SNI) records.
* **Socket Level Engineering:** Mapped low-level TCP keepalive socket constants and raw network interfaces to handle stateful connection monitoring and packet re-ordering.

### Database & Information Management Systems
*Developer | SQL, PostgreSQL, Python*  
* Designed normalized relational database schemas (3NF) with optimized indexing, complex relational queries, and stored procedures for transaction management.

---

## TECHNICAL SKILLS

* **Programming Languages:** Python (Proficient/Core), Go, MQL5 / C++, C#, SQL, JavaScript/TypeScript, Bash/Shell
* **Systems & Networking:** Network Protocol Design, DNS Tunneling, SOCKS5, Raw Socket Programming, Packet Manipulation (Scapy, WinDivert), DPI Circumvention, ARQ Reliability, MTU Discovery
* **Quantitative & Financial Computing:** Algorithmic Execution, Dynamic Risk Modeling, Multi-Timeframe Technical Indicators, Financial Time-Series Analysis
* **Scientific Computing & Computer Vision:** OpenCV, NumPy, SciPy, Scikit-learn, Pandas, Matplotlib, Seaborn
* **Cryptography & Security:** ChaCha20, AES-GCM, Symmetric Ciphers, Secure Tunneling, Network Obfuscation
* **Mathematical & Algorithmic Competencies:** Linear Algebra, Matrix Decompositions (SVD), Optical Flow, Dynamic Programming, Numerical Optimization
* **Tools & Developer Environments:** Git, GitHub, VS Code, Linux (Ubuntu), macOS, Conda, Jupyter Notebook, Docker & Docker Compose

---

## LANGUAGE PROFICIENCY

* **English:** Advanced / Professional Academic (IELTS Academic in preparation, Target: 6.5–7.5 / CEFR C1)
* **Persian (Farsi):** Native
* **German:** None / Planned (Intent to study upon relocation for social integration and daily life)

---

## RESIDENCY & JURISDICTION PROFILE

* **Current Legal Residency:** Sultanate of Oman (Holds valid Oman Resident Card / Civil ID)
* **Visa Application Jurisdiction:** Eligible for direct, fast-track processing at the German Embassy in Muscat (*Deutsche Botschaft Maskat*)
* **Family Ties in Germany:** Immediate family (parents and brother) legally residing and established in Ulm, Baden-Württemberg (Guaranteed accommodation and local stability)
