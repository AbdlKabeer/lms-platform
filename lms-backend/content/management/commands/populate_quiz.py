

import uuid
from django.core.management.base import BaseCommand
from account.models import User
from content.models import Course, Quiz, QuizQuestion
from django.db import transaction as db_transaction


class Command(BaseCommand):
    help = 'Populates the database with fake video, user, and progress data'



    courses = [
        {
            "courseTitle": "CSC 111 - Introduction to Computer Science",
            "courseDescription": "This course introduces students to the fundamental concepts of computer science, including algorithms",
            "courseCode": "CSC 111",
            "questions": [
            {
            "question": "What is the Input-Process-Output (IPO) representation of a computer system?",
            "options": {
                "A": "Process → Input → Output",
                "B": "Output → Input → Process",
                "C": "Input → Process → Output",
                "D": "None of the above"
            },
            "answer": "C"
            },
            {
            "question": "Which of the following describes data?",
            "options": {
                "A": "Raw facts like scores or names",
                "B": "Processed and meaningful information",
                "C": "Only numeric values",
                "D": "None of the above"
            },
            "answer": "A"
            },
            {
            "question": "What was the primary component of first-generation computers?",
            "options": {
                "A": "Transistors",
                "B": "Vacuum tubes",
                "C": "Integrated Circuits",
                "D": "Microprocessors"
            },
            "answer": "B"
            },
            {
            "question": "What type of computer combines the features of both analog and digital computers?",
            "options": {
                "A": "Mainframe",
                "B": "Digital",
                "C": "Hybrid",
                "D": "Analog"
            },
            "answer": "C"
            },
            {
            "question": "Which of the following devices is an output device?",
            "options": {
                "A": "Keyboard",
                "B": "Scanner",
                "C": "Monitor",
                "D": "Mouse"
            },
            "answer": "C"
            },
            {
            "question": "What does a compiler do?",
            "options": {
                "A": "Converts high-level language code to machine language all at once",
                "B": "Translates code line by line",
                "C": "Converts assembly language to machine language",
                "D": "Translates machine language to high-level language"
            },
            "answer": "A"
            },
            {
            "question": "Which logic gate produces a 'true' output only if both inputs are 'true'?",
            "options": {
                "A": "OR Gate",
                "B": "AND Gate",
                "C": "NOT Gate",
                "D": "XOR Gate"
            },
            "answer": "B"
            },
            {
            "question": "What is the base of the decimal number system?",
            "options": {
                "A": "2",
                "B": "8",
                "C": "10",
                "D": "16"
            },
            "answer": "C"
            },
            {
            "question": "Who is regarded as the first computer programmer?",
            "options": {
                "A": "Charles Babbage",
                "B": "Ada Lovelace",
                "C": "Blaise Pascal",
                "D": "John von Neumann"
            },
            "answer": "B"
            },
            {
            "question": "What does the acronym DBMS stand for?",
            "options": {
                "A": "Data Binary Management System",
                "B": "Digital Base Management System",
                "C": "Database Management System",
                "D": "Data Backup Management System"
            },
            "answer": "C"
            }
        ]
        },
        {
            "courseTitle": "ICS 101 - Introduction to Information Science",
            "courseDescription": "This course introduces students to the fundamental concepts of information science, including data",
            "courseCode": "ICS 101",
            "questions": [
            {
            "question": "What is Information Science primarily concerned with?",
            "options": {
                "A": "Building hardware components",
                "B": "Manipulating and disseminating data",
                "C": "Teaching computer programming",
                "D": "Designing communication channels"
            },
            "answer": "B"
            },
            {
            "question": "Which of the following differentiates data from information?",
            "options": {
                "A": "Data is raw, while information is processed",
                "B": "Data is meaningful, while information is not",
                "C": "Data requires translation, while information does not",
                "D": "Data is always numerical, while information is textual"
            },
            "answer": "A"
            },
            {
            "question": "What is the main characteristic of misinformation?",
            "options": {
                "A": "It is deliberately false",
                "B": "It is unintentionally misleading",
                "C": "It is always accurate",
                "D": "It provides statistical insights"
            },
            "answer": "B"
            },
            {
            "question": "Which type of data is collected directly by a researcher?",
            "options": {
                "A": "Secondary data",
                "B": "Qualitative data",
                "C": "Primary data",
                "D": "Quantitative data"
            },
            "answer": "C"
            },
            {
            "question": "What is the base unit of data representation in computers?",
            "options": {
                "A": "Byte",
                "B": "Bit",
                "C": "Word",
                "D": "Character"
            },
            "answer": "B"
            },
            {
            "question": "What is the primary function of a Transaction Processing System (TPS)?",
            "options": {
                "A": "Long-term strategic decision-making",
                "B": "Supporting day-to-day operations",
                "C": "Managing employee performance",
                "D": "Conducting market research"
            },
            "answer": "B"
            },
            {
            "question": "What does ICT stand for?",
            "options": {
                "A": "Information and Communication Technology",
                "B": "International Computing Trends",
                "C": "Internet and Computer Technologies",
                "D": "Integrated Communication Tools"
            },
            "answer": "A"
            },
            {
            "question": "Which of the following is an example of qualitative data?",
            "options": {
                "A": "The student is tall",
                "B": "There are 50 students in the class",
                "C": "The average score is 75%",
                "D": "The total height of the team is 10 meters"
            },
            "answer": "A"
            },
            {
            "question": "What is the main role of the Central Processing Unit (CPU) in a computer?",
            "options": {
                "A": "Storing long-term data",
                "B": "Interpreting and executing instructions",
                "C": "Displaying processed information",
                "D": "Managing network connections"
            },
            "answer": "B"
            },
            {
            "question": "Which of the following is a characteristic of effective communication?",
            "options": {
                "A": "One-way message delivery",
                "B": "Mutual understanding between sender and receiver",
                "C": "Use of complex technical terms",
                "D": "No feedback from the receiver"
            },
            "answer": "B"
            }
        ]
        },
        {
            "courseTitle": "PHY 115 - Introduction to Physics",
            "courseDescription": "This course introduces students to the fundamental principles of physics, including mechanics",
            "courseCode": "PHY 115",
            "questions": [
            {
            "question": "What is the primary focus of kinematics?",
            "options": {
                "A": "The causes of motion",
                "B": "The mathematical description of motion",
                "C": "The relationship between force and energy",
                "D": "The effect of friction on objects"
            },
            "answer": "B"
            },
            {
            "question": "Which of the following best defines displacement?",
            "options": {
                "A": "The total distance covered by a particle",
                "B": "The change in position of a particle with direction included",
                "C": "The rate of change of distance with time",
                "D": "The magnitude of velocity at a given time"
            },
            "answer": "B"
            },
            {
            "question": "What is the value of the acceleration due to gravity near the surface of the Earth?",
            "options": {
                "A": "9.8 m/s",
                "B": "9.8 m/s²",
                "C": "9.8 km/s",
                "D": "9.8 km/s²"
            },
            "answer": "B"
            },
            {
            "question": "Which of the following quantities is a scalar?",
            "options": {
                "A": "Velocity",
                "B": "Displacement",
                "C": "Speed",
                "D": "Force"
            },
            "answer": "C"
            },
            {
            "question": "In Newton’s first law of motion, what term describes the resistance of an object to changes in its state of motion?",
            "options": {
                "A": "Inertia",
                "B": "Momentum",
                "C": "Force",
                "D": "Acceleration"
            },
            "answer": "A"
            },
            {
            "question": "Which of the following describes potential energy?",
            "options": {
                "A": "Energy an object has due to its motion",
                "B": "Energy stored in an object due to its position",
                "C": "Energy transferred between objects",
                "D": "Energy lost due to friction"
            },
            "answer": "B"
            },
            {
            "question": "What is the unit of pressure in the International System (SI)?",
            "options": {
                "A": "N/m² (Pascal)",
                "B": "kg/m³ (Density)",
                "C": "m/s² (Acceleration)",
                "D": "J (Joule)"
            },
            "answer": "A"
            },
            {
            "question": "Which type of collision conserves both momentum and kinetic energy?",
            "options": {
                "A": "Elastic collision",
                "B": "Inelastic collision",
                "C": "Perfectly inelastic collision",
                "D": "Explosive collision"
            },
            "answer": "A"
            },
            {
            "question": "What does the law of conservation of energy state?",
            "options": {
                "A": "Energy can be created but not destroyed",
                "B": "Energy can be converted from one form to another, but the total energy remains constant",
                "C": "Kinetic energy is always conserved in collisions",
                "D": "Energy is lost when work is done"
            },
            "answer": "B"
            },
            {
            "question": "What is the restoring force for a simple harmonic oscillator, such as a mass on a spring?",
            "options": {
                "A": "Gravitational force",
                "B": "Frictional force",
                "C": "Elastic force proportional to displacement",
                "D": "Centripetal force"
            },
            "answer": "C"
            }
        ]
        },
        {
            "courseTitle": "Networking Fundamentals",
            "courseDescription": "This course covers the basics of computer networking, including network architecture, protocols",
            "courseCode": "CSC 101",
            "questions": [
            {
            "question": "What is the primary purpose of a server in a network?",
            "options": {
                "A": "To connect nodes to the internet",
                "B": "To store and manage data for clients",
                "C": "To function as a central processing unit",
                "D": "To route data packets across the network"
            },
            "answer": "B"
            },
            {
            "question": "Which topology connects all nodes in a closed loop?",
            "options": {
                "A": "Bus topology",
                "B": "Ring topology",
                "C": "Star topology",
                "D": "Mesh topology"
            },
            "answer": "B"
            },
            {
            "question": "Which switching technique involves establishing a dedicated communication path between the source and destination?",
            "options": {
                "A": "Packet Switching",
                "B": "Circuit Switching",
                "C": "Message Switching",
                "D": "Dynamic Switching"
            },
            "answer": "B"
            },
            {
            "question": "What does NIC stand for in networking?",
            "options": {
                "A": "Network Information Channel",
                "B": "Network Interface Card",
                "C": "Node Interconnection Card",
                "D": "Network Interchange Connector"
            },
            "answer": "B"
            },
            {
            "question": "Which of the following is an advantage of star topology?",
            "options": {
                "A": "It is cost-effective and easy to expand",
                "B": "It can accommodate high traffic levels",
                "C": "It does not depend on a central node",
                "D": "It avoids single points of failure"
            },
            "answer": "A"
            },
            {
            "question": "In circuit switching, what are the three key phases?",
            "options": {
                "A": "Data Establishment, Data Transfer, Data Recovery",
                "B": "Circuit Establishment, Data Transfer, Circuit Disconnect",
                "C": "Routing, Switching, Signaling",
                "D": "Node Setup, Communication, Termination"
            },
            "answer": "B"
            },
            {
            "question": "Which topology is highly dependent on the wire connecting components?",
            "options": {
                "A": "Star topology",
                "B": "Ring topology",
                "C": "Mesh topology",
                "D": "Bus topology"
            },
            "answer": "B"
            },
            {
            "question": "What is the main limitation of circuit switching for data communication?",
            "options": {
                "A": "It cannot handle voice traffic",
                "B": "Low utilization of bandwidth for bursty data",
                "C": "Complex routing requirements",
                "D": "High error rates in transmission"
            },
            "answer": "B"
            },
            {
            "question": "What is the primary function of a repeater in a network?",
            "options": {
                "A": "To amplify analog signals for long distances",
                "B": "To connect multiple networks together",
                "C": "To recover and retransmit digital signals",
                "D": "To act as a central communication hub"
            },
            "answer": "C"
            },
            {
            "question": "Which parameter defines the number of distinct symbols transmitted per second?",
            "options": {
                "A": "Bit Rate",
                "B": "Baud Rate",
                "C": "Signal-to-Noise Ratio",
                "D": "Bandwidth"
            },
            "answer": "B"
            }
        ]
        },
        {
            "courseTitle": "ICT Architecture and Communication",
            "courseDescription": "This course covers the fundamental concepts of ICT architecture and communication, including network",
            "courseCode": "ICT 101",
            "questions": [
            {
            "question": "What is the main purpose of ICT architecture in an organization?",
            "options": {
                "A": "To define employee roles and responsibilities",
                "B": "To support and integrate business functions and strategies",
                "C": "To handle customer relations",
                "D": "To increase hardware storage capacity"
            },
            "answer": "B"
            },
            {
            "question": "Which of the following is NOT an element of ICT infrastructure?",
            "options": {
                "A": "ICT Resources",
                "B": "ICT Services",
                "C": "ICT Management",
                "D": "ICT Revenue"
            },
            "answer": "D"
            },
            {
            "question": "What is the first step in preparing ICT architecture?",
            "options": {
                "A": "Analyzing data storage",
                "B": "Implementing communication channels",
                "C": "Starting with ICT planning",
                "D": "Testing the network infrastructure"
            },
            "answer": "C"
            },
            {
            "question": "Which of the following is an example of ICT services?",
            "options": {
                "A": "Computer hardware",
                "B": "E-learning",
                "C": "Data management software",
                "D": "Network cables"
            },
            "answer": "B"
            },
            {
            "question": "What is a key element of effective communication?",
            "options": {
                "A": "Credibility",
                "B": "Understanding",
                "C": "Continuity",
                "D": "Feedback"
            },
            "answer": "B"
            },
            {
            "question": "Which is NOT part of the 7 C's of Communication?",
            "options": {
                "A": "Clarity",
                "B": "Channels",
                "C": "Credibility",
                "D": "Connectivity"
            },
            "answer": "D"
            },
            {
            "question": "What is a common internal barrier to communication?",
            "options": {
                "A": "Noise",
                "B": "Poor listening skills",
                "C": "Static on the radio",
                "D": "Technical jargon"
            },
            "answer": "B"
            },
            {
            "question": "Which of the following is an example of a semantic barrier?",
            "options": {
                "A": "Misinterpretation due to word choice",
                "B": "Emotional resistance",
                "C": "Physical noise in the environment",
                "D": "Geographic distance"
            },
            "answer": "A"
            },
            {
            "question": "What does 'fields of experience' in psychosocial barriers refer to?",
            "options": {
                "A": "The physical location of communication",
                "B": "People's backgrounds, values, and biases",
                "C": "The format of the message",
                "D": "Availability of communication channels"
            },
            "answer": "B"
            },
            {
            "question": "Which type of barrier includes static on the radio or a dropped phone connection?",
            "options": {
                "A": "Semantic barriers",
                "B": "Physical barriers",
                "C": "Psychosocial barriers",
                "D": "Process barriers"
            },
            "answer": "B"
            }
        ]
        },
        {
            "courseTitle": "Computer Architecture and Assembly Language",
            "courseDescription": "This course covers the fundamental concepts of computer architecture and assembly language programming.",
            'courseCode': "CSC 102",
            "questions": [
            {
            "question": "Which of the following is the only language a computer directly understands?",
            "options": {
                "A": "High-Level Language",
                "B": "Machine Language",
                "C": "Assembly Language",
                "D": "Fourth-Generation Language"
            },
            "answer": "B"
            },
            {
            "question": "What is an advantage of High-Level Language (HLL)?",
            "options": {
                "A": "Faster execution than Machine Language",
                "B": "Does not require a translator",
                "C": "Easier to write, debug, and maintain",
                "D": "Machine-dependent"
            },
            "answer": "C"
            },
            {
            "question": "What type of memory is volatile and loses data when power is switched off?",
            "options": {
                "A": "ROM",
                "B": "RAM",
                "C": "Secondary Memory",
                "D": "Cache"
            },
            "answer": "B"
            },
            {
            "question": "In binary number representation, what is the result of the 1's complement of 11011001₂?",
            "options": {
                "A": "10100110₂",
                "B": "00100110₂",
                "C": "11000101₂",
                "D": "11100111₂"
            },
            "answer": "B"
            },
            {
            "question": "Which register is primarily used for arithmetic and logical computations in the Intel 8086 processor?",
            "options": {
                "A": "BX",
                "B": "CX",
                "C": "DX",
                "D": "AX"
            },
            "answer": "D"
            },
            {
            "question": "What does the Direction Flag (DF) in the control registers of the Intel 8086 indicate?",
            "options": {
                "A": "Enables or disables hardware interrupts",
                "B": "Controls left-to-right or right-to-left string operations",
                "C": "Indicates overflow of an arithmetic operation",
                "D": "Determines if the CPU operates in single-step mode"
            },
            "answer": "B"
            },
            {
            "question": "Which addressing mode directly uses a register to store the memory address of an operand?",
            "options": {
                "A": "Direct Memory Addressing",
                "B": "Register Indirect Addressing",
                "C": "Immediate Addressing",
                "D": "Base Relative Addressing"
            },
            "answer": "B"
            },
            {
            "question": "Which of the following instructions is used to copy data from the source operand to the destination operand in assembly language?",
            "options": {
                "A": "ADD",
                "B": "MOV",
                "C": "PUSH",
                "D": "POP"
            },
            "answer": "B"
            },
            {
            "question": "What is the maximum amount of main memory that the Intel 8086 processor can directly access in real mode?",
            "options": {
                "A": "512 KB",
                "B": "1 MB",
                "C": "2 MB",
                "D": "16 MB"
            },
            "answer": "B"
            },
            {
            "question": "What type of instructions are ADD and SUB in the Intel 8086 instruction set?",
            "options": {
                "A": "Data Transfer Instructions",
                "B": "Arithmetic Instructions",
                "C": "Control Instructions",
                "D": "Branch Instructions"
            },
            "answer": "B"
            }
        ]
        },
        {
            "courseTitle": "Database Management Systems (DBMS)",
            "courseDescription": "This course covers the fundamental concepts of database management systems, including data modeling",
            "courseCode": "CSC 103",
            "questions": [
            {
            "question": "What is a Database Management System (DBMS)?",
            "options": {
                "a": "A software package for managing and controlling access to databases.",
                "b": "A hardware system that processes data.",
                "c": "A method to physically store books in a library.",
                "d": "A type of programming language."
            },
            "answer": "a"
            },
            {
            "question": "Which of the following is NOT a limitation of the file-based system?",
            "options": {
                "a": "Data duplication",
                "b": "Incompatibility of files",
                "c": "High data integrity",
                "d": "Fixed queries"
            },
            "answer": "c"
            },
            {
            "question": "What is the primary goal of normalization in databases?",
            "options": {
                "a": "To store data redundantly across multiple tables.",
                "b": "To minimize redundancy and simplify data maintenance.",
                "c": "To create complex relationships between tables.",
                "d": "To reduce the overall size of the database system."
            },
            "answer": "b"
            },
            {
            "question": "In the relational model, how are relationships between tables implemented?",
            "options": {
                "a": "Through hierarchical data arrangements.",
                "b": "Using explicit network connections.",
                "c": "By matching columns in two or more tables.",
                "d": "By storing data in a flat file system."
            },
            "answer": "c"
            },
            {
            "question": "What is the logical level of data abstraction in a DBMS?",
            "options": {
                "a": "It describes how data is physically stored.",
                "b": "It defines the part of the database visible to the end user.",
                "c": "It describes what data is stored and the relationships among them.",
                "d": "It represents a single table in a database."
            },
            "answer": "c"
            },
            {
            "question": "Which of the following is NOT an advantage of database processing?",
            "options": {
                "a": "Controlled redundancy",
                "b": "High recovery complexity",
                "c": "Data independence",
                "d": "Enhanced data sharing"
            },
            "answer": "b"
            },
            {
            "question": "What defines an attribute in an Entity-Relationship (E-R) model?",
            "options": {
                "a": "A database operation.",
                "b": "A property or characteristic of an entity.",
                "c": "A relationship between two entities.",
                "d": "A type of database schema."
            },
            "answer": "b"
            },
            {
            "question": "Which of these is a primary function of a DBMS?",
            "options": {
                "a": "Selling database software to users.",
                "b": "Ensuring manual update of data in all user systems.",
                "c": "Storing, retrieving, and updating data efficiently.",
                "d": "Establishing physical connections between data centers."
            },
            "answer": "c"
            },
            {
            "question": "What is a primary key in a relational database?",
            "options": {
                "a": "A field that contains duplicate values.",
                "b": "A unique identifier for a record in a table.",
                "c": "A relationship between two entities.",
                "d": "A key used for physical storage of data."
            },
            "answer": "b"
            },
            {
            "question": "What does data independence in DBMS imply?",
            "options": {
                "a": "Data and programs depend on each other.",
                "b": "The structure of the database can change without changing application programs.",
                "c": "Data is stored separately in isolated files.",
                "d": "Users must manually update all related files."
            },
            "answer": "b"
            }
        ]
        },
        {
            "courseTitle": "Computer Architecture",
            "courseDescription": "This course covers the fundamental concepts of computer architecture, including instruction set architectur",
            'courseCode': 'CSC 104',
            "questions": [
            {
            "question": "What is Boolean Algebra used for in computer architecture?",
            "options": {
                "a": "Designing and analyzing digital circuits",
                "b": "Managing cache memory",
                "c": "Organizing databases",
                "d": "Handling data compression"
            },
            "answer": "a"
            },
            {
            "question": "Which gate produces an output of 1 only if all its inputs are high?",
            "options": {
                "a": "OR gate",
                "b": "AND gate",
                "c": "NOT gate",
                "d": "XOR gate"
            },
            "answer": "b"
            },
            {
            "question": "What is the main characteristic of DRAM?",
            "options": {
                "a": "It is non-volatile memory.",
                "b": "It is faster than cache memory.",
                "c": "It requires periodic refreshing.",
                "d": "It is used for permanent storage."
            },
            "answer": "c"
            },
            {
            "question": "In cache memory, what is temporal locality?",
            "options": {
                "a": "Accessing data stored far apart",
                "b": "Frequently referencing the same memory location",
                "c": "Using memory without referencing any data",
                "d": "Using random data access techniques"
            },
            "answer": "b"
            },
            {
            "question": "What is the purpose of a DMA controller?",
            "options": {
                "a": "To manage cache operations",
                "b": "To allow data transfer without CPU intervention",
                "c": "To enhance CPU processing speed",
                "d": "To prioritize interrupt requests"
            },
            "answer": "b"
            },
            {
            "question": "Which type of bus allows data transfer without being controlled by a clock signal?",
            "options": {
                "a": "Synchronous bus",
                "b": "Asynchronous bus",
                "c": "Data bus",
                "d": "Power bus"
            },
            "answer": "b"
            },
            {
            "question": "What does a page table in virtual memory manage?",
            "options": {
                "a": "Storage for cache memory",
                "b": "Addresses for physical and virtual memory mapping",
                "c": "The speed of access to data",
                "d": "Interrupt priorities"
            },
            "answer": "b"
            },
            {
            "question": "What is the advantage of write-back caching over write-through caching?",
            "options": {
                "a": "It avoids updating main memory immediately.",
                "b": "It requires less memory space.",
                "c": "It minimizes cache memory usage.",
                "d": "It increases interrupt handling efficiency."
            },
            "answer": "a"
            },
            {
            "question": "What is the function of the parity bit in memory?",
            "options": {
                "a": "Correcting multi-bit errors",
                "b": "Detecting single-bit errors",
                "c": "Enhancing memory capacity",
                "d": "Reducing access latency"
            },
            "answer": "b"
            },
            {
            "question": "In pipelining, which of the following improves instruction processing?",
            "options": {
                "a": "Reducing clock cycles",
                "b": "Fetching multiple instructions simultaneously",
                "c": "Eliminating cache memory usage",
                "d": "Using lossy compression for instructions"
            },
            "answer": "b"
            }
        ]
        },
        {
            "courseTitle": "Functional Programming",
            "courseDescription": "Functional programming is a paradigm that emphasizes the use of pure functions",
            "courseCode": "CSC 105",
            "questions": [
            {
            "question": "What is a programming paradigm?",
            "options": {
                "a": "A specific programming language",
                "b": "A style or approach to programming",
                "c": "A set of predefined functions in programming",
                "d": "A hardware-based computing method"
            },
            "answer": "b"
            },
            {
            "question": "Which of the following is NOT a characteristic of functional programming?",
            "options": {
                "a": "Use of recursion for flow control",
                "b": "Emphasis on 'what' to compute rather than 'how'",
                "c": "Mutable state variables",
                "d": "Referential transparency"
            },
            "answer": "c"
            },
            {
            "question": "What is the main purpose of lambda calculus in functional programming?",
            "options": {
                "a": "To model concurrent programming",
                "b": "To provide a mathematical foundation",
                "c": "To implement hardware components",
                "d": "To enhance object-oriented design"
            },
            "answer": "b"
            },
            {
            "question": "Which functional programming language is considered purely functional?",
            "options": {
                "a": "Python",
                "b": "Haskell",
                "c": "Lisp",
                "d": "JavaScript"
            },
            "answer": "b"
            },
            {
            "question": "What distinguishes pure functional languages from impure ones?",
            "options": {
                "a": "Lack of object-oriented features",
                "b": "Avoidance of mutable data",
                "c": "Support for parallel programming",
                "d": "Usage of only lambda expressions"
            },
            "answer": "b"
            },
            {
            "question": "What does 'referential transparency' mean in functional programming?",
            "options": {
                "a": "Functions depend on mutable state",
                "b": "Function outputs are consistent given the same inputs",
                "c": "Functions alter the global state during execution",
                "d": "Functions handle multiple tasks simultaneously"
            },
            "answer": "b"
            },
            {
            "question": "How does functional programming handle iterative processes?",
            "options": {
                "a": "Using loops",
                "b": "Using recursion",
                "c": "Using sequential execution",
                "d": "Using event handlers"
            },
            "answer": "b"
            },
            {
            "question": "Which of these is a higher-order function in functional programming?",
            "options": {
                "a": "A function that modifies global variables",
                "b": "A function that takes other functions as arguments",
                "c": "A function that operates without parameters",
                "d": "A function that only performs side effects"
            },
            "answer": "b"
            },
            {
            "question": "What is a key disadvantage of functional programming?",
            "options": {
                "a": "High efficiency in execution",
                "b": "Complex debugging due to side effects",
                "c": "Larger memory requirements for computations",
                "d": "Lack of support for nested functions"
            },
            "answer": "c"
            },
            {
            "question": "Which functional programming technique allows defining infinite lists?",
            "options": {
                "a": "Lazy evaluation",
                "b": "Loop iteration",
                "c": "Parallel processing",
                "d": "Imperative state control"
            },
            "answer": "a"
            }
        ]
        },
        {
            "courseTitle": "Operating Systems",
            "courseDescription": "This course covers the fundamental concepts of operating systems, including process management, memory management, file systems",
            "courseCode": "CSC 139",
            "questions": [
            {
            "question": "What is an Operating System (OS)?",
            "options": {
                "A": "A hardware component that processes data.",
                "B": "Software that manages hardware and system resources.",
                "C": "A system that creates new hardware components.",
                "D": "A tool used only for printing documents."
            },
            "answer": "B"
            },
            {
            "question": "Which of the following was the first widely-used operating system for personal computers?",
            "options": {
                "A": "Windows 95",
                "B": "Mac OS",
                "C": "CP/M",
                "D": "MS-DOS"
            },
            "answer": "C"
            },
            {
            "question": "In the context of operating systems, what does RAM stand for?",
            "options": {
                "A": "Random Access Memory",
                "B": "Rapid Access Mode",
                "C": "Read Access Memory",
                "D": "Real-time Application Manager"
            },
            "answer": "A"
            },
            {
            "question": "What key feature did UNIX introduce that contributed to its widespread adoption?",
            "options": {
                "A": "Graphical user interface (GUI)",
                "B": "Multitasking and multi-user capabilities",
                "C": "Voice-controlled commands",
                "D": "Exclusive support for Intel processors"
            },
            "answer": "B"
            },
            {
            "question": "What is a primary disadvantage of threads in a process?",
            "options": {
                "A": "They take up too much memory.",
                "B": "They are harder to write and debug.",
                "C": "They cannot share resources.",
                "D": "They do not support multitasking."
            },
            "answer": "B"
            },
            {
            "question": "Which memory type retains data even when the computer is powered off?",
            "options": {
                "A": "RAM",
                "B": "ROM",
                "C": "SRAM",
                "D": "DRAM"
            },
            "answer": "B"
            },
            {
            "question": "What is the main purpose of a file system in an operating system?",
            "options": {
                "A": "To connect peripheral devices to the CPU.",
                "B": "To manage files and directories for storage and retrieval.",
                "C": "To compile programs into executable formats.",
                "D": "To encrypt data for security purposes."
            },
            "answer": "B"
            },
            {
            "question": "Which of the following describes the 'Best-Fit' placement algorithm in dynamic memory management?",
            "options": {
                "A": "Allocates the first available block of memory.",
                "B": "Allocates the largest block of memory.",
                "C": "Allocates the smallest block of memory sufficient for the process.",
                "D": "Allocates memory blocks randomly."
            },
            "answer": "C"
            },
            {
            "question": "What was the purpose of IBM's Virtual Machine (VM) operating system introduced in 1972?",
            "options": {
                "A": "To run games on personal computers.",
                "B": "To allow concurrent execution of multiple operating systems.",
                "C": "To replace the UNIX operating system.",
                "D": "To enable mobile device compatibility."
            },
            "answer": "B"
            },
            {
            "question": "Which of these is a mobile operating system?",
            "options": {
                "A": "CP/M",
                "B": "Windows 3.0",
                "C": "Android",
                "D": "UNIX"
            },
            "answer": "C"
            }
        ]
        }
    ]



    def handle(self, *args, **kwargs):
        users = User.objects.all()
        for user in users:
            user.set_password("PerDev@10")
            user.save()
            print(user.email)

        return
    
        with db_transaction.atomic():
            self.create_courses()



    # Function to create 10 tutor users
    def create_tutors(self):
        users = User.objects.filter(email__icontains='lecturer.com')
        for user in users:
            user.delete()
        
        tutors_data = [
            {"title":"Dr.","email": "tutor1@lecturer.com", "first_name": "John", "last_name": "Adetola", "gender": "Male", "ethnicity": "Caucasian"},
            {"title":"Dr.","email": "tutor2@lecturer.com", "first_name": "AbdulKabeer", "last_name": "Olanrewaju", "gender": "Female", "ethnicity": "Asian"},
            {"title":"Dr.","email": "tutor3@lecturer.com", "first_name": "Taofeek", "last_name": "Salaudeen", "gender": "Male", "ethnicity": "Hispanic"},
            {"title":"Dr.","email": "tutor4@lecturer.com", "first_name": "David", "last_name": "Akinola", "gender": "Female", "ethnicity": "Black"},
            {"title":"Dr.","email": "tutor5@lecturer.com", "first_name": "Joseph", "last_name": "Bajeh", "gender": "Male", "ethnicity": "Caucasian"},
            {"title":"Dr.","email": "tutor6@lecturer.com", "first_name": "Lawal", "last_name": "Soliu", "gender": "Female", "ethnicity": "Middle Eastern"},
            {"title":"Dr.","email": "tutor7@lecturer.com", "first_name": "Nelson", "last_name": "Chinedu", "gender": "Male", "ethnicity": "African American"},
            {"title":"Dr.","email": "tutor8@lecturer.com", "first_name": "Ahmod", "last_name": "Afeez", "gender": "Female", "ethnicity": "Latino"},
            {"title":"Dr.","email": "tutor9@lecturer.com", "first_name": "Kolawole", "last_name": "Adetoye", "gender": "Male", "ethnicity": "Native American"},
            {"title":"Dr.","email": "tutor10@lecturer.com", "first_name": "Rufus", "last_name": "Oladele", "gender": "Female", "ethnicity": "Pacific Islander"}
        ]
        
        users_list = []
        for tutor in tutors_data:
            user = User.objects.create(
                id=uuid.uuid4(),
                email=f"{tutor['first_name'].lower()}{tutor['last_name'].lower()}@lecturer.com",
                first_name=f"{tutor['title']} {tutor['first_name']}",
                last_name=tutor["last_name"],
                gender=tutor["gender"],
                ethnicity=tutor["ethnicity"],
                app_level_role="tutor",  # Set the role to tutor
                is_active=True,
                has_registered_courses=False,
                is_verify=True 
            )
            user.set_password("PerDev@10") 
            user.save()
            users_list.append(user)

        return users_list

            
    def create_courses(self):
        tutors  = self.create_tutors()
        for course in Course.objects.all():
            course.delete()
            
        for index, course in enumerate(self.courses):
            course_obj = Course.objects.create(
                id=uuid.uuid4(),
                title=course["courseTitle"],
                description=course["courseDescription"],
                code=course["courseCode"],
                units=2,
            )
            course_obj.instructor = tutors[index]
            course_obj.save()
            course_obj._generate_schedule()
            # create all the couser quiz
            quiz = Quiz.objects.create(
                id=uuid.uuid4(),
                title=course["courseTitle"] + " Quiz",
                description=course["courseDescription"],
                course=course_obj,
                instructor=course_obj.instructor
            )
            for question in course["questions"]:
                if 'A' in question['options']:
                    quiz_question = QuizQuestion.objects.create(
                        id=uuid.uuid4(),
                        question_text=question["question"],
                        quiz=quiz,
                        answer_1=question['options']['A'],
                        answer_2=question['options']['B'],
                        answer_3=question['options']['C'],
                        answer_4=question['options']['D'],
                        correct_answer=question['options'][question['answer']]
                    )
                else:
                    quiz_question = QuizQuestion.objects.create(
                        id=uuid.uuid4(),
                        question_text=question["question"],
                        quiz=quiz,
                        answer_1=question['options']['a'],
                        answer_2=question['options']['b'],
                        answer_3=question['options']['c'],
                        answer_4=question['options']['d'],
                        correct_answer=question['options'][question['answer']]
                    )
                


# Call the function to create tutors


