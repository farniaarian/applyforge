# Academic Curriculum Vitae (Wissenschaftlicher Lebenslauf)
**Specialization:** Cognitive Systems, Artificial Intelligence & Computer Vision  
**Target Program:** M.Sc. Cognitive Systems — Universität Ulm (University of Ulm), Germany  
**Applicant:** Arian Farnia  
**Email:** arian2012f@gmail.com | **GitHub:** github.com/ArianFR | **Location:** Tehran, Iran  

---

## ACADEMIC PROFILE
Computer Science graduate with strong mathematical, algorithmic, and computational competencies, dedicated to pursuing advanced research in Artificial Intelligence, Computer Vision, and Cognitive Systems at Universität Ulm. Experienced in developing medical image processing algorithms, optical flow motion estimators, and predictive machine learning models. Holds a Bachelor of Science in Computer Science from IAU Science and Research Branch (Anabin Status: **H+**, GPA: 15.67 / 20, German scale: **~2.3**, *Gut*).

---

## EDUCATION

**Bachelor of Science in Computer Science**  
*Islamic Azad University, Science and Research Branch (Tehran, Iran)*  
*September 2020 – July 2024*  
* **Cumulative GPA:** 15.67 / 20.00 (German Bavarian Equivalent: **2.3** / *Gut*)  
* **Institutional Accreditation:** Anabin **H+** (Higher Education Institution fully recognized in Germany)  
* **Selected Mathematical & Theoretical Coursework:** Linear Algebra, Differential Equations, Engineering Mathematics, Probability & Statistics, Discrete Mathematics, Design and Analysis of Algorithms, Data Structures, Automata & Formal Languages.  
* **Selected Applied & AI Coursework:** Artificial Intelligence, Machine Learning Project, Database Systems, Computer Vision Principles, Operating Systems, Advanced Computer Architecture.

---

## RESEARCH & ADVANCED TECHNICAL PROJECTS

**Hakim-Sono: Ultrasound Computer Vision & Anatomical Kinematics Tracking Pipeline**  
*Lead Developer & Researcher | Python, OpenCV, NumPy, Matplotlib, SVD*  
* Developed a complete computational vision pipeline for real-time tracking of anatomical landmarks (cervix, rectum, ultrasound probe) in medical ultrasound sequences.
* Implemented multi-point **Lucas-Kanade Pyramidal Optical Flow** (`calcOpticalFlowPyrLK`), engineering custom fallback logic and status matrices to counter acoustic attenuation and speckle noise.
* Formulated a quantitative kinematic metric for **Directional Dissociation** ($A = 1 - \cos\theta$) and **Temporal Sliding Index (SI)** to evaluate non-rigid soft tissue deformation.
* Utilized **Singular Value Decomposition (SVD)** on centered coordinate sets to determine principal deformation axes ($A_l$) and dynamic trajectory deviations.
* Engineered an interactive visual scrubber and frame-by-frame diagnostic overlay with trajectory plotting for clinical kinematic evaluation.

**Machine Learning & Predictive Analysis Suite**  
*Researcher / Developer | Python, Scikit-learn, Pandas, NumPy*  
* Designed and benchmarked supervised machine learning models for classification, regression, and clustering tasks.
* Executed end-to-end data preprocessing pipelines: feature scaling, dimensionality reduction, cross-validation, and ROC/AUC performance evaluation.
* Analyzed hyperparameter sensitivity and bias-variance trade-offs across various algorithmic architectures.

**Production Server Infrastructure, Virtualization & Docker Orchestration**  
*DevOps & Systems Engineer | Linux (Ubuntu/Debian), Docker, Docker Compose, Nginx, Bash, Systemd*  
* Architected an automated Bash-driven server provisioning framework for deploying isolated, multi-tenant container stacks in production (`/opt/stores/`) with automated directory creation, port reservation, and secrets generation.
* Engineered multi-container Docker Compose stacks with container isolation, custom bridge networks, volume persistence, and auto-restart policies.
* Configured high-performance Nginx reverse proxy configurations with WebSocket connection upgrades, payload restrictions, and automated SSL/TLS renewal.
* Administered cloud VPS nodes, managing network virtualization layers (WireGuard, OpenVPN, GRE/IPIP tunnels, 6to4) and kernel TCP tuning to maximize throughput under hostile network latency.

**SpeedRiskManager & Trade Observatory: Quantitative Trading Systems & Risk Engines**  
*Quantitative Software Developer | Python, MQL5 (C++ Dialect), AsyncIO, Pandas, NumPy, Docker*  
* Developed **SpeedRiskManager_MT5**, a low-latency execution and risk-modeling Expert Advisor in MQL5, dynamically calculating lot sizes via broker tick values and mathematical drawdown constraints across multi-asset classes.
* Implemented **Trade Observatory Bot**, an asynchronous market monitoring system using mathematical detection of regular and hidden RSI divergences combined with a 4-factor confidence scoring model across multi-timeframe intervals (M5 to D1).

**MasterDnsVPN & SNI-Spoofing: Distributed Systems & Network Packet Manipulation**  
*Systems & Network Engineer | Go, Python, Scapy, WinDivert, SOCKS5, Cryptography*  
* Engineered **MasterDnsVPN**, a resilient DNS tunneling proxy in Go with a custom Automatic Repeat reQuest (ARQ) sliding-window retransmission protocol over lossy UDP/DNS streams and symmetric encryption (**ChaCha20**, **AES-128/256-GCM**).
* Built **SNI-Spoofing**, a low-level packet-crafting tool utilizing raw sockets, Scapy, and WinDivert to bypass Deep Packet Inspection (DPI) through TLS ClientHello SNI fragmentation and IP/TCP header manipulation.

**Algorithmic Optimization & Computational Complexity**  
*Python, C++*  
* Solved algorithmic optimization problems on the Quera programming platform, emphasizing dynamic programming, graph search algorithms (Dijkstra, A*), and optimal memory management.

---

## PROFESSIONAL SOFTWARE EXPERIENCE

**Systems & DevOps Engineer / Backend Developer**  
*Freelance & Collaborative Projects*  
*2022 – Present*  
* Provisioned, hardened, and maintained production Linux servers (Ubuntu/Debian) across cloud VPS environments, optimizing system uptime and storage lifecycle.
* Architected multi-container Docker and Docker Compose stacks; developed turnkey Bash automation scripts for isolated multi-instance provisioning with dynamic port mapping and automated secrets generation.
* Automated Nginx reverse proxies with dynamic upstream bindings, WebSocket tunneling, client rate limits, and automated Let's Encrypt SSL/TLS certificates via Certbot.
* Applied Linux kernel network performance optimizations (`sysctl.conf`, TCP BBR congestion control, expanded socket buffers) and configured virtual network interfaces (WireGuard, TUN/TAP, GRE/IPIP tunnels).
* Designed asynchronous Python backend services and modular RESTful APIs interfacing with relational databases (PostgreSQL, SQLite/aiosqlite).

---

## TECHNICAL & RESEARCH SKILLS

* **Linux & Server Administration:** Linux OS Internals (Ubuntu/Debian), Shell/Bash Scripting, Systemd Services, Kernel Network Tuning (`sysctl.conf`, TCP BBR), Nginx Web Server & Reverse Proxy, Let's Encrypt SSL/TLS, Iptables/UFW
* **Virtualization & Containerization:** Virtualization Fundamentals, Docker, Docker Compose, Multi-Stage Builds, Container Networking, Volume Persistence, VPS Cloud Administration
* **Core Programming:** Python (Advanced/Core), Go, MQL5 / C++, C#, SQL, Shell/Bash
* **Scientific & Vision Libraries:** OpenCV, NumPy, SciPy, Matplotlib, Scikit-learn, Pandas, Seaborn
* **Distributed Systems & Networking:** Protocol Design, DNS Tunneling, ARQ Retransmission, Raw Sockets, Scapy, DPI Circumvention, SOCKS5, WireGuard, Cryptography (ChaCha20, AES-GCM)
* **Mathematics & Algorithmic Methods:** Lucas-Kanade Optical Flow, Singular Value Decomposition (SVD), Matrix Factorization, Numerical Optimization, Graph Theory
* **Tools & Platforms:** Git/GitHub, Linux CLI, macOS, VS Code, Conda Environments, Docker & Docker Compose

---

## LANGUAGE PROFICIENCY

* **English:** Advanced / Academic Level (IELTS Academic in preparation, Target: 6.5–7.5)
* **German:** None / Planned (Intent to study upon relocation for social integration and daily life)
* **Persian:** Native
