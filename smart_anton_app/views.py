from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import HttpResponseRedirect, Http404, HttpResponse
from django.urls import reverse
from django.conf import settings
from django.core.mail import EmailMessage
from django.template.loader import get_template, TemplateDoesNotExist
from .models import ContactMessage
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Master Product Catalog for NL Technologies Digital Transformation Suite
# To add a new product in the future, simply add a new dictionary to this list.
PRODUCTS_CATALOG = [
    {
        'slug': 'smart-andon',
        'title': 'Smart Andon System',
        'category': 'Shop-Floor Escalation & IIoT',
        'badge': 'Flagship Platform',
        'is_featured': True,
        'has_custom_page': True,
        'url_name': 'smart_anton_app:home',
        'image': 'images/smart_andon_flow.jpg',
        'icon': 'fas fa-bell',
        'short_desc': 'Noiseless wireless supervisor alert via helmet earphone, station revolving beacon, and dual gangway LCDs.',
        'full_desc': 'Industry 4.0 wireless Andon system engineered for high-noise assembly lines. Delivers instant station-level alerts to supervisors without shop-floor sirens while displaying real-time Plan vs. Actual KPIs and downtime telemetry.',
        'highlights': [
            'Noiseless Helmet Earphone Voice/Beep Alert (Line + Station ID)',
            'Station Push Button & High-Visibility Revolving Beacon',
            'Dual Gangway LCDs: Rotating KPIs (Idle) & Fluctuating Alert',
            'Wireless RF / Wi-Fi, MTTA/MTTR Logging & MES/PLC Sync'
        ],
    },
    {
        'slug': 'redbin',
        'title': 'Red Bin System (TPS)',
        'category': 'Quality & Defect Containment',
        'badge': 'Quality Suite',
        'is_featured': True,
        'has_custom_page': True,
        'url_name': 'smart_anton_app:redbin_detail',
        'image': 'images/red.png',
        'icon': 'fas fa-trash-can-arrow-up',
        'short_desc': 'Lean & TPS closed-loop scrap accounting, daily CFT stand-up review, and Two-Track 5-Why defect containment.',
        'full_desc': 'Transform every defect into a treasure of information. Digital route cards, shift-wise cross-functional stand-ups, occurrence & outflow 5-Why analysis, CAPA countdown, and horizontal Yokoten deployment across sister lines.',
        'highlights': [
            'Digital Route Cards & Barcode Defect Segregation',
            'Cross-Functional (CFT) Daily Stand-Up Attendance Tracker',
            'Two-Track 5-Why Diagnostic Canvas (Occurrence & Outflow)',
            'Real-Time Pareto (80/20) & Scrap Cost Recovery Analytics'
        ],
    },
    {
        'slug': '4m',
        'title': '4M Change Management',
        'category': 'Quality & Process Governance',
        'badge': 'Process Governance',
        'is_featured': True,
        'has_custom_page': True,
        'url_name': 'smart_anton_app:four_m_detail',
        'image': 'images/4m.png',
        'icon': 'fas fa-arrows-split-up-and-left',
        'short_desc': 'Automated governance and digital interlocks for Man, Machine, Material, and Method changes.',
        'full_desc': 'End-to-end digital 4M change governance interlocking operator skill matrix, machine parameters, material lot containment, and SOP revision push to guarantee zero uncertified changes and full IATF 16949 audit readiness.',
        'highlights': [
            'Zero Uncertified Manning with Real-time Skill Interlocks',
            'First-Piece Measurement Approvals & CMM Integration',
            'Automated Customer PCN Dispatch & Audit Trails',
            'Live Shift Status Board with SLA Escalations'
        ],
    },
    {
        'slug': 'dojo-2-0',
        'title': 'Dojo 2.0',
        'category': 'Workforce & Skill Excellence',
        'badge': 'Digital Training Suite',
        'is_featured': True,
        'has_custom_page': True,
        'url_name': 'smart_anton_app:dojo_detail',
        'image': 'images/dojo2.jpg',
        'icon': 'fas fa-graduation-cap',
        'short_desc': 'Smart workforce training, digital skill matrix, and OJT verification system.',
        'full_desc': 'Next-generation training dojo enabling standard operating practice certifications, interactive digital assessments, and real-time station readiness verification.',
        'highlights': [
            'Digital Skill Matrix with Level 1-4 Competency Gates',
            'Interactive OJT Modules with Touchscreen & Video Guidance',
            'Automated Skill Expiry & Recertification Triggers',
            'Seamless Integration with 4M Man Pillar Operator Deployment'
        ],
    },
    {
        'slug': 'crm',
        'title': 'Marketing & Sales CRM',
        'category': 'Customer & Sales',
        'badge': 'Sales Intelligence',
        'is_featured': True,
        'has_custom_page': True,
        'url_name': 'smart_anton_app:crm_detail',
        'image': 'images/crm/banner-img.png',
        'icon': 'fas fa-handshake',
        'short_desc': 'Centralized lead intelligence, opportunity pipeline, and automated sales workflows.',
        'full_desc': 'Enterprise Sales & Marketing CRM engineered to centralize customer communications, automate lead nurture pipelines, track real-time sales heatmaps, and optimize deal conversion rates.',
        'highlights': [
            'Strategic Account Management & 360 Customer Profiles',
            'Eagle-Eye Sales Funnel & Real-time Revenue Forecasting',
            'Automated Follow-ups, Quotation & Workflow Triggers',
            'Regional Sales Heatmap & Dynamic Performance Dashboards'
        ],
    },
    {
        'slug': 'wms',
        'title': 'Warehouse Management (WMS)',
        'category': 'Supply Chain & Logistics',
        'badge': 'Smart Logistics',
        'is_featured': True,
        'has_custom_page': True,
        'url_name': 'smart_anton_app:wms_detail',
        'image': 'images/wms.png',
        'icon': 'fas fa-warehouse',
        'short_desc': 'Intelligent warehouse management for raw materials, FG bins, and dock logistics.',
        'full_desc': 'Optimize storage density, putaway rules, pick paths, and shipping staging with barcode/QR verification.',
        'highlights': [
            'Dynamic Bin Location Mapping & Optimized Putaway',
            'Pick-to-Light & Barcode Scanning for Zero Pick Errors',
            'Dock Appointment Scheduling & Cross-Docking',
            'ERP Sync with SAP, Oracle, and Custom MES'
        ],
    },
    {
        'slug': 'apqp',
        'title': 'APQP / PPAP Portal',
        'category': 'Product Development & NPI',
        'badge': 'New Product Introduction',
        'is_featured': False,
        'has_custom_page': False,
        'url_name': None,
        'image': 'images/apqp.png',
        'icon': 'fas fa-diagram-project',
        'short_desc': 'Advanced Product Quality Planning and PPAP element submission tracking.',
        'full_desc': 'Digital gate-review workflow guiding design to mass-production handoff, tracking all 18 AIAG PPAP elements in real-time.',
        'highlights': [
            'Stage-Gate Milestone Management with SLA Trackers',
            'Digital AIAG PPAP 18-Element Repository & Approvals',
            'Synchronized DFMEA & PFMEA Dynamic Linkages',
            'Customer Program Feasibility & Tooling Trial Logs'
        ],
    },
    {
        'slug': 'qualins',
        'title': 'Quality Inspection',
        'category': 'Quality & Inspection',
        'badge': 'Automated Inspection',
        'is_featured': False,
        'has_custom_page': False,
        'url_name': None,
        'image': 'images/qualins.png',
        'icon': 'fas fa-clipboard-check',
        'short_desc': 'Digital inspection terminals for incoming, in-line, and final QA verification.',
        'full_desc': 'Replaces manual paper logbooks with touch-friendly tablets, connected digital gauges, and automated pass/fail limits.',
        'highlights': [
            'Bluetooth Gauge / Caliper Wireless Reading Capture',
            'Real-Time Cpk / Ppk Statistical Process Control Calculations',
            'Mandatory Photo Evidence for Visual Defect Rejection',
            'Instant Line-Stop Signal on Out-of-Tolerance Trend'
        ],
    },
    {
        'slug': 'wip',
        'title': 'Work In Progress (WIP)',
        'category': 'Production & Supply Chain',
        'badge': 'Shop Floor Tracking',
        'is_featured': False,
        'has_custom_page': False,
        'url_name': None,
        'image': 'images/wip.png',
        'icon': 'fas fa-cubes-stacked',
        'short_desc': 'Real-time production tracking, bin-level FIFO, and WIP bottleneck visualization.',
        'full_desc': 'Track every sub-assembly and semi-finished tote across buffer zones, stamping, welding, paint, and final assembly lines.',
        'highlights': [
            'Barcode / RFID Tote & Bin Tracking Across Stations',
            'Dynamic Buffer Sizing & Bottleneck Alerts',
            'FIFO Governance with Expired Shelf-Life Interlocks',
            'Sub-assembly to Final Vehicle / Part Batch Genealogy'
        ],
    },
    {
        'slug': 'qms',
        'title': 'Quality Management (QMS)',
        'category': 'Quality & Compliance',
        'badge': 'IATF 16949 Ready',
        'is_featured': False,
        'has_custom_page': False,
        'url_name': None,
        'image': 'images/qms.png',
        'icon': 'fas fa-shield-halved',
        'short_desc': 'Enterprise quality management system for end-to-end automotive standards compliance.',
        'full_desc': 'Unified digital QMS controlling incoming, in-process, and final inspection stages, calibration tracking, and internal audit cycles.',
        'highlights': [
            'Automated Control Plan & Inspection Standard Deployment',
            'Gauge & Tool Calibration Management with Expiry Alerts',
            'Non-Conformance Report (NCR) & Customer Complaint Escalations',
            'Comprehensive IATF 16949 / ISO 9001 Compliance Modules'
        ],
    },
    {
        'slug': 'asset',
        'title': 'Asset Management',
        'category': 'Plant & Maintenance',
        'badge': 'Asset Lifecycle',
        'is_featured': False,
        'has_custom_page': False,
        'url_name': None,
        'image': 'images/asset.png',
        'icon': 'fas fa-barcode',
        'short_desc': 'Track asset lifecycle, tooling molds, location history, and depreciation status.',
        'full_desc': 'QR-coded asset tracking providing complete visibility into plant machinery, spare tooling, and critical molds.',
        'highlights': [
            'QR-Code Tagging & Geo-Location Tracking on Shop Floor',
            'Tooling Shot-Count Monitoring & Refurbishment Alerts',
            'Depreciation Calculation & Regulatory Compliance',
            'Asset Maintenance & Breakdown Service Records'
        ],
    },
    {
        'slug': 'inventory',
        'title': 'Inventory Management',
        'category': 'Supply Chain & Logistics',
        'badge': 'Stock Optimization',
        'is_featured': False,
        'has_custom_page': False,
        'url_name': None,
        'image': 'images/IMS.png',
        'icon': 'fas fa-boxes-packing',
        'short_desc': 'Smart inventory optimization, safety stock thresholds, and automatic reordering.',
        'full_desc': 'Eliminate stockouts and excess buffer inventory with predictive demand forecasting and automated supplier PO signals.',
        'highlights': [
            'Real-Time Perpetual Inventory Reconciliation',
            'ABC / FSN Inventory Classification & Min-Max Levels',
            'Automated Replenishment Orders via Supplier Portal',
            'Multi-Store & Plant-to-Plant Stock Transfer Workflows'
        ],
    },
    {
        'slug': 'maintenance',
        'title': 'Maintenance 2.0 (TPM)',
        'category': 'Plant & Maintenance',
        'badge': 'Predictive TPM',
        'is_featured': False,
        'has_custom_page': False,
        'url_name': None,
        'image': 'images/maintenance.png',
        'icon': 'fas fa-screwdriver-wrench',
        'short_desc': 'Autonomous maintenance checklists, breakdown ticketing, and MTBF / MTTR analytics.',
        'full_desc': 'Transform plant upkeep from reactive firefighting into systematic Total Productive Maintenance (TPM).',
        'highlights': [
            'Shift Preventive Maintenance Digital Checklists',
            'Breakdown SOS Alerting with Technician Dispatch Timers',
            'Automated MTBF, MTTR, and OEE Impact Analytics',
            'Spares Consumption & Reorder Integration'
        ],
    },
    {
        'slug': 'dispatch',
        'title': 'Dispatch Management',
        'category': 'Supply Chain & Logistics',
        'badge': 'Outbound Logistics',
        'is_featured': False,
        'has_custom_page': False,
        'url_name': None,
        'image': 'images/dispatchms.png',
        'icon': 'fas fa-truck-fast',
        'short_desc': 'Outbound shipment coordination, vehicle gate passes, and delivery verification.',
        'full_desc': 'Streamline the outbound journey from packaging line to customer dock with barcode-scanned invoice matching and GPS vehicle passes.',
        'highlights': [
            'Customer Packing Slip & ASN Generator',
            'Barcode-Scanned Truck Loading to Prevent Wrong Delivery',
            'Digital Gate Pass with Security Guard Tablet Sign-off',
            'Electronic Proof of Delivery (e-POD) Archival'
        ],
    },
    {
        'slug': 'lms',
        'title': 'Learning Management (LMS)',
        'category': 'Workforce & Skill Excellence',
        'badge': 'Digital Learning',
        'is_featured': False,
        'has_custom_page': False,
        'url_name': None,
        'image': 'images/lms.png',
        'icon': 'fas fa-book-open-reader',
        'short_desc': 'Enterprise manufacturing academy, SOP video learning, and compliance testing.',
        'full_desc': 'Centralized learning hub for plant onboarding, safety standards, and technical role-based certifications.',
        'highlights': [
            'Standardized Micro-Learning Video Modules on Tablets',
            'Automated Compliance & Safety Renewal Assessments',
            'Certification Record Linking Directly to Shop Floor Manning',
            'Multi-lingual Content Delivery for Diverse Teams'
        ],
    },
    {
        'slug': 'poka-yoke',
        'title': 'Poka-Yoke System',
        'category': 'Quality & Inspection',
        'badge': 'Zero Defect',
        'is_featured': False,
        'has_custom_page': False,
        'url_name': None,
        'image': 'images/error.png',
        'icon': 'fas fa-ban',
        'short_desc': 'Hardware-interlocked error proofing, pick-to-light, and vision inspection.',
        'full_desc': 'Integrates PLC signals, pick sensors, torque drivers, and camera inspection to make assembly errors physically impossible.',
        'highlights': [
            'Torque Tool Controller Interlocks with Angle/Torque Validation',
            'Pick-to-Light Bin Guidance with Light Grid Interlocks',
            'AI Vision Verification of Critical Component Placement',
            'No-Good (NG) Part Auto-Ejection and Carrier Lockout'
        ],
    },
]

def get_product_by_slug(slug):
    """Helper to retrieve a product dict by its slug."""
    for product in PRODUCTS_CATALOG:
        if product['slug'] == slug:
            return product
    return None

# ==================== MASTER RED BIN ADVANTAGES ====================
RED_BIN_ADVANTAGES = [
    {
        'num': '01',
        'title': 'Defect Containment & Customer Protection',
        'badge': 'Zero Defect Escapes',
        'icon': 'fas fa-shield-halved',
        'color': '#ef4444',
        'bg_light': '#fef2f2',
        'tagline': 'Quarantining rejects immediately at workstations prevents non-conforming parts from reaching customers.',
        'points': [
            'Zero defect escapes to downstream stations or customer delivery',
            'Immediate shift-level containment stops running defective batches',
            'Defect tagging provides 100% physical and digital quarantine segregation'
        ]
    },
    {
        'num': '02',
        'title': 'True Root Cause Discovery',
        'badge': 'Two-Track 5-Why',
        'icon': 'fas fa-magnifying-glass-chart',
        'color': '#8b5cf6',
        'bg_light': '#f5f3ff',
        'tagline': 'Moves beyond superficial blame like "operator error" to fix systemic equipment and process failures.',
        'points': [
            'Diagnoses physical Occurrence Cause (why the machine produced the defect)',
            'Diagnoses Outflow/Escape Cause (why the inspection barrier failed to catch it)',
            'Permanently eliminates chronic defect recurrence across all shifts'
        ]
    },
    {
        'num': '03',
        'title': 'Cross-Functional Team Ownership',
        'badge': 'Silo-Breaking Gemba',
        'icon': 'fas fa-users-gear',
        'color': '#0284c7',
        'bg_light': '#f0f9ff',
        'tagline': 'Unites Operators, Quality, Maintenance, and Tooling around the physical bin to solve problems together.',
        'points': [
            'Empowers machine operators to take active ownership in quality decisions',
            'Replaces inter-department finger-pointing with joint Gemba accountability',
            'Daily stand-up roll call ensures all 5 disciplines collaborate directly'
        ]
    },
    {
        'num': '04',
        'title': 'Direct Cost Reduction & Scrap Control',
        'badge': 'Lower COPQ',
        'icon': 'fas fa-chart-line-down',
        'color': '#10b981',
        'bg_light': '#f0fdf4',
        'tagline': 'Dramatically reduces Cost of Poor Quality (COPQ), raw material scrap weight, and rework labor.',
        'points': [
            '80/20 Pareto focus targets the vital 20% causes creating 80% scrap',
            'Direct financial savings in scrap tonnage, tooling wear, and energy waste',
            'Real-time financial visibility into scrap cost per shift, machine, and part'
        ]
    },
    {
        'num': '05',
        'title': 'Standardization & Continuous Kaizen',
        'badge': 'Yokoten & APQP',
        'icon': 'fas fa-arrows-spin',
        'color': '#f59e0b',
        'bg_light': '#fffbeb',
        'tagline': 'Keeps manufacturing documents alive and replicates proven countermeasures across sister machines.',
        'points': [
            'Mandatory updates to SOPs/Work Standards, PFMEA, and Control Plans',
            'Horizontal Deployment (Yokoten) broadcasts fixes to sister lines plant-wide',
            'Converts shop-floor scrap into permanent institutional knowledge'
        ]
    },
    {
        'num': '06',
        'title': 'Audit & Regulatory Compliance',
        'badge': 'IATF 16949 / ISO 9001',
        'icon': 'fas fa-file-circle-check',
        'color': '#0d9488',
        'bg_light': '#f0fdfa',
        'tagline': 'Provides the closed-loop digital traceability demanded by major automotive OEMs and global quality auditors.',
        'points': [
            'Full compliance with IATF 16949, ISO 9001, and TPM audit standards',
            'Every countermeasure carries a single owner, SLA timer, and verification proof',
            'Instant one-click export of digital QRQC & Quality Flash Reports for audits'
        ]
    }
]


# ==================== 1. HOME VIEW (Smart Andon Flagship & Connected Suite) ====================
def home(request):
    """
    Main Landing Page / Portal:
    Showcases the Smart Andon System (Noiseless Wireless Alert & Industry 4.0 Line Status)
    with brief, precise shop-floor terminologies, process flow, and connected suite links.
    """
    other_products = [p for p in PRODUCTS_CATALOG if p['slug'] != 'smart-andon']

    andon_components = [
        {
            'num': '01',
            'title': 'Wireless Operator Call Stations',
            'role': 'Operator Input',
            'icon': 'fas fa-circle-dot',
            'color': '#dc2626',
            'image': 'images/andon/call_station.jpg',
            'desc': 'Allow operators to request assistance without wired connections.'
        },
        {
            'num': '02',
            'title': 'Wireless Andon Tower Lights',
            'role': 'Visual Localization',
            'icon': 'fas fa-lightbulb',
            'color': '#f59e0b',
            'image': 'images/andon/tower_light.jpg',
            'desc': 'Provide highly visible color-coded alerts throughout the production floor.'
        },
        {
            'num': '03',
            'title': 'Digital Andon Boards',
            'role': 'Line Status & Timers',
            'icon': 'fas fa-tv',
            'color': '#10b981',
            'image': 'images/andon/digital_board.jpg',
            'desc': 'Display active alerts, machine status, production information, and response timers.'
        },
        {
            'num': '04',
            'title': 'Central Monitoring Software',
            'role': 'Plant-Wide Control',
            'icon': 'fas fa-desktop',
            'color': '#0284c7',
            'image': 'images/andon/central_software.jpg',
            'desc': 'Receives wireless alerts from all production areas and provides centralized monitoring.'
        },
        {
            'num': '05',
            'title': 'Mobile Notification System',
            'role': 'Noiseless & Mobile Alerts',
            'icon': 'fas fa-mobile-screen-button',
            'color': '#8b5cf6',
            'image': 'images/andon/mobile_notification.jpg',
            'desc': 'Sends alerts directly to smartphones, tablets, or supervisor helmet earphones.'
        },
        {
            'num': '06',
            'title': 'Reporting Dashboard',
            'role': 'Historical Analytics',
            'icon': 'fas fa-chart-pie',
            'color': '#0f172a',
            'image': 'images/andon/reporting_dashboard.jpg',
            'desc': 'Stores historical event data for performance analysis and continuous improvement.'
        },
    ]

    process_steps = [
        {'step': '01', 'title': 'Normal Operation', 'icon': 'fas fa-play-circle', 'color': '#10b981', 'desc': 'Gangway LCDs rotate Plan vs. Actual & KPIs.'},
        {'step': '02', 'title': 'Abnormality Occurs', 'icon': 'fas fa-circle-exclamation', 'color': '#06b6d4', 'desc': 'Operator detects line or station deviation.'},
        {'step': '03', 'title': 'Andon Triggered', 'icon': 'fas fa-hand-pointer', 'color': '#f97316', 'desc': 'Operator presses station Andon push button.'},
        {'step': '04', 'title': 'Visual Beacon Active', 'icon': 'fas fa-lightbulb', 'color': '#ef4444', 'desc': 'Red revolving light pinpoints exact station.'},
        {'step': '05', 'title': 'Noiseless Alert', 'icon': 'fas fa-headphones', 'color': '#0284c7', 'desc': 'Helmet earphone delivers Line & Station ID.'},
        {'step': '06', 'title': 'Gangway LCD Escalation', 'icon': 'fas fa-tv', 'color': '#6366f1', 'desc': 'Start & End LCDs flash red ALERT screen.'},
        {'step': '07', 'title': 'Resolve & Contain', 'icon': 'fas fa-wrench', 'color': '#8b5cf6', 'desc': 'Supervisor resolves root cause at station.'},
        {'step': '08', 'title': 'Reset & Normalize', 'icon': 'fas fa-rotate-left', 'color': '#059669', 'desc': 'Button reset; beacon OFF & LCDs resume.'},
    ]

    lcd_idle_items = [
        {'icon': 'fas fa-chart-bar', 'label': 'Production Plan vs. Actual'},
        {'icon': 'fas fa-clock', 'label': 'Hourly Production Status'},
        {'icon': 'fas fa-bullseye', 'label': 'Target Achievement %'},
        {'icon': 'fas fa-shield-halved', 'label': 'Safety Messages'},
        {'icon': 'fas fa-check-double', 'label': 'Quality Alerts'},
        {'icon': 'fas fa-book-open', 'label': 'Standard Work Instructions'},
    ]

    i40_capabilities = [
        {
            'title': 'Cable-Free Installation',
            'icon': 'fas fa-wifi',
            'tag': 'RF / Wi-Fi',
            'desc': 'Wireless communication eliminates complex wiring and reduces installation time.',
            'items': [],
        },
        {
            'title': 'Real-Time Alerts',
            'icon': 'fas fa-bolt',
            'tag': 'Instant Signal',
            'desc': 'Production issues are communicated instantly across the factory.',
            'items': [],
        },
        {
            'title': 'Automatic Escalation',
            'icon': 'fas fa-arrow-up-right-dots',
            'tag': 'SLA Timer',
            'desc': 'Alerts are automatically forwarded if initial responses exceed predefined limits.',
            'items': [],
        },
        {
            'title': 'Mobile Notifications',
            'icon': 'fas fa-mobile-screen-button',
            'tag': 'Anywhere Access',
            'desc': 'Maintenance personnel receive alerts wherever they are within the facility.',
            'items': [],
        },
        {
            'title': 'Machine Integration',
            'icon': 'fas fa-plug',
            'tag': 'Industry 4.0',
            'desc': 'Supports direct communication with:',
            'items': ['PLCs', 'Sensors', 'SCADA', 'MES', 'ERP', 'Production monitoring software'],
        },
        {
            'title': 'Multi-Line Monitoring',
            'icon': 'fas fa-layer-group',
            'tag': 'Central Dashboard',
            'desc': 'Monitor multiple production lines from a centralized dashboard.',
            'items': [],
        },
        {
            'title': 'Cloud Connectivity',
            'icon': 'fas fa-cloud',
            'tag': 'Remote Visibility',
            'desc': 'Remote managers can monitor production alerts from any location.',
            'items': [],
        },
        {
            'title': 'Historical Reporting',
            'icon': 'fas fa-chart-line',
            'tag': 'Analytics',
            'desc': 'Generate reports on:',
            'items': ['Downtime', 'Response time', 'Alert frequency', 'Maintenance performance', 'Production interruptions'],
        },
    ]

    benefits = [
        {'icon': 'fas fa-chart-line', 'title': 'Improved Productivity', 'desc': 'Production interruptions are resolved more quickly, increasing equipment availability.'},
        {'icon': 'fas fa-eye', 'title': 'Higher Visibility', 'desc': 'Real-time station status, gangway LCDs, and alerts provide clear floor-wide visibility.'},
        {'icon': 'fas fa-bolt', 'title': 'Faster Installation', 'desc': 'Wireless deployment significantly reduces installation time compared to wired systems.'},
        {'icon': 'fas fa-clock', 'title': 'Reduced Downtime', 'desc': 'Immediate alerts enable maintenance teams to respond faster.'},
        {'icon': 'fas fa-up-down-left-right', 'title': 'Greater Flexibility', 'desc': 'Production lines can be expanded or reconfigured without major electrical modifications.'},
        {'icon': 'fas fa-comments', 'title': 'Better Communication', 'desc': 'Real-time notifications eliminate delays between operators and support teams.'},
        {'icon': 'fas fa-expand-arrows-alt', 'title': 'Increased Scalability', 'desc': 'New machines and production lines can easily be added to the system.'},
        {'icon': 'fas fa-industry', 'title': 'Enhanced Smart Factory Readiness', 'desc': 'Wireless communication supports Industry 4.0 and digital transformation initiatives.'},
    ]

    wired_vs_wireless = [
        {
            'metric': 'Installation & Wiring',
            'wired': 'Trenching, cable trays, and electrical contractors',
            'wireless': 'Zero-wiring plug-and-play retrofit'
        },
        {
            'metric': 'Layout Agility',
            'wired': 'Rigid; requires rewiring on line reconfiguration',
            'wireless': 'Instant relocation for cellular/lean lines'
        },
        {
            'metric': 'Connectivity',
            'wired': 'Hardwired Ethernet / multi-core / serial',
            'wireless': 'RF (150-500 m), Wi-Fi, BLE'
        },
        {
            'metric': 'Escalation & Telemetry',
            'wired': 'Local tower light / buzzer only',
            'wireless': 'Helmet earphone, gangway LCD, mobile & MTTA/MTTR logs'
        },
        {
            'metric': 'Scalability & ROI',
            'wired': 'High upfront CapEx per added station',
            'wireless': 'Rapid ROI; add nodes in minutes without downtime'
        },
    ]

    rollout_steps = [
        {
            'num': '01',
            'title': 'Site & Signal Survey',
            'desc': 'Map weld-bay barriers and place RF/Wi-Fi gateways to eliminate dead zones.'
        },
        {
            'num': '02',
            'title': 'Hybrid Legacy Retrofit',
            'desc': 'Bridge existing PLCs and machines using wireless call nodes and IoT modules.'
        },
        {
            'num': '03',
            'title': 'Escalation SLA Rules',
            'desc': 'Configure timer-based escalation from floor supervisor to plant leadership.'
        },
        {
            'num': '04',
            'title': 'Kaizen & TPM Onboarding',
            'desc': 'Train operators on single-touch call/reset and feed logs into OEE reviews.'
        },
    ]

    tower_colors = [
        {'color': '#10b981', 'name': 'Green', 'meaning': 'Normal Operation'},
        {'color': '#eab308', 'name': 'Yellow', 'meaning': 'Warning / Attention'},
        {'color': '#dc2626', 'name': 'Red', 'meaning': 'Machine Fault / Stop'},
        {'color': '#2563eb', 'name': 'Blue', 'meaning': 'Material Request'},
        {'color': '#94a3b8', 'name': 'White', 'meaning': 'Operator Assistance'},
    ]

    industries = [
        {'icon': 'fas fa-car', 'name': 'Automotive', 'focus': 'Assembly lines & equipment faults'},
        {'icon': 'fas fa-microchip', 'name': 'Electronics', 'focus': 'Line stops & quality defects'},
        {'icon': 'fas fa-box-open', 'name': 'Packaging', 'focus': 'Line throughput & jam alerts'},
        {'icon': 'fas fa-capsules', 'name': 'Pharmaceuticals', 'focus': 'Batch compliance & monitoring'},
        {'icon': 'fas fa-utensils', 'name': 'Food & Beverage', 'focus': 'Filling & packaging alerts'},
        {'icon': 'fas fa-cubes', 'name': 'Injection Molding', 'focus': 'Cycle delays & press faults'},
        {'icon': 'fas fa-shirt', 'name': 'Textiles', 'focus': 'Weaving, knitting & spinning'},
        {'icon': 'fas fa-warehouse', 'name': 'Logistics & WMS', 'focus': 'Material call & dock movement'},
    ]

    challenges_mitigated = [
        {'title': 'Signal Coverage', 'desc': 'RF/Wi-Fi gateway placement eliminates large-plant dead zones.'},
        {'title': 'Network Security', 'desc': 'Encrypted industrial wireless links with device authentication.'},
        {'title': 'Legacy Equipment', 'desc': 'Retrofit IoT modules bridge older machines without PLC replacement.'},
        {'title': 'Operator Adoption', 'desc': 'Single-touch workflow & concise training drive floor acceptance.'},
    ]

    future_trends = [
        {'icon': 'fas fa-brain', 'title': 'AI Pattern Analysis', 'desc': 'Recommends preventive actions from alert history.'},
        {'icon': 'fas fa-wave-square', 'title': 'Predictive Maintenance', 'desc': 'Detects anomalies before breakdowns occur.'},
        {'icon': 'fas fa-server', 'title': 'Edge Computing', 'desc': 'Processes local alerts with sub-second latency.'},
        {'icon': 'fas fa-cubes-stacked', 'title': 'Digital Twins', 'desc': 'Mirrors live station states in virtual factory models.'},
        {'icon': 'fas fa-signal', 'title': '5G Connectivity', 'desc': 'Ultra-low latency wireless across dense shop floors.'},
    ]

    how_it_works = [
        {
            'num': '1',
            'step': 'Step 1',
            'title': 'Issue Detection',
            'icon': 'fas fa-triangle-exclamation',
            'color': '#dc2626',
            'subtitle': 'Production issues are detected through:',
            'tech_detail': '24V PLC dry-contact, push-button, or IIoT sensor event debounced in < 50 ms with Station & Line ID.',
            'items': [
                'Operator call buttons',
                'PLCs',
                'Industrial IoT sensors',
                'Machine controllers',
                'Vision inspection systems',
                'Safety devices',
            ],
        },
        {
            'num': '2',
            'step': 'Step 2',
            'title': 'Wireless Signal Transmission',
            'icon': 'fas fa-wifi',
            'color': '#0284c7',
            'subtitle': 'Transmitted via secure wireless protocols:',
            'tech_detail': 'Encrypted RF (150-500 m), BLE, or industrial Wi-Fi with ACK retry.',
            'items': [
                'Wi-Fi',
                'Radio Frequency (RF)',
                'Bluetooth Low Energy (BLE)',
                'Industrial wireless protocols',
            ],
        },
        {
            'num': '3',
            'step': 'Step 3',
            'title': 'Alert Distribution',
            'icon': 'fas fa-bell',
            'color': '#f59e0b',
            'subtitle': 'Immediate multi-channel notifications to:',
            'tech_detail': 'Parallel dispatch to tower lights, Digital Andon boards, helmet earphones, and mobile devices.',
            'items': [
                'Tower lights',
                'Digital Andon boards',
                'Mobile devices',
                'Maintenance teams',
                'Supervisors',
                'Production managers',
            ],
        },
        {
            'num': '4',
            'step': 'Step 4',
            'title': 'Escalation',
            'icon': 'fas fa-arrow-up-right-dots',
            'color': '#8b5cf6',
            'subtitle': 'Time-bound SLA enforcement:',
            'tech_detail': 'Automated SLA watchdog timers escalate unresolved alerts to higher-level personnel.',
            'items': [
                'Automated escalation rules',
                'Predefined response timer',
                'Notifies higher-level personnel if unresolved',
            ],
        },
        {
            'num': '5',
            'step': 'Step 5',
            'title': 'Reporting',
            'icon': 'fas fa-chart-column',
            'color': '#10b981',
            'subtitle': 'Every event recorded for analysis:',
            'tech_detail': 'Timestamps press, acknowledge, and reset events for MTTA, MTTR, root-cause Pareto, and OEE.',
            'items': [
                'Alert type',
                'Response time',
                'Resolution time',
                'Machine affected',
                'Root cause',
                'Downtime duration',
            ],
        },
    ]

    context = {
        'title': 'Smart Andon System | Noiseless Wireless Andon & Industry 4.0 Escalation',
        'products': PRODUCTS_CATALOG,
        'other_products': other_products,
        'andon_components': andon_components,
        'how_it_works': how_it_works,
        'process_steps': process_steps,
        'lcd_idle_items': lcd_idle_items,
        'i40_capabilities': i40_capabilities,
        'benefits': benefits,
        'wired_vs_wireless': wired_vs_wireless,
        'rollout_steps': rollout_steps,
        'tower_colors': tower_colors,
        'industries': industries,
        'challenges_mitigated': challenges_mitigated,
        'future_trends': future_trends,
    }
    return render(request, 'home.html', context)


# ==================== 2. DEDICATED RED BIN PRODUCT VIEW ====================
def redbin_detail(request):
    """
    Dedicated, deep-dive Red Bin Platform page:
    Showcases the complete Toyota Production System (TPS) Red Bin methodology,
    5 Pillars, Two-Track 5-Why Diagnostic Canvas, CFT Gemba Stand-up,
    and Real-Time Executive Pareto & Scrap Cost Analytics.
    """
    redbin_product = get_product_by_slug('redbin')
    all_products = PRODUCTS_CATALOG

    pillars = [
        {
            'num': '01',
            'title': 'Quarantine & Segregation',
            'subtitle': 'Catch & Tag',
            'icon': 'fas fa-tag',
            'color': '#ef4444',
            'badge': 'Physical Isolation',
            'tagline': 'Instant containment preventing non-conforming parts from reaching customers.',
            'deliverable': 'Digital Route Card & Defect Tag',
            'points': [
                'Immediate barcode/QR tagging at station failure',
                'Captures part ID, machine, shift, operator & defect mode',
                'Physically isolated into designated, locked red bins',
                'Zero mix-up risk with good production inventory'
            ]
        },
        {
            'num': '02',
            'title': 'The Daily Stand-Up',
            'subtitle': 'Cross-Functional Review',
            'icon': 'fas fa-users-viewfinder',
            'color': '#f97316',
            'badge': 'Shift Gemba',
            'tagline': 'Shop-floor gemba review with the multi-disciplinary team.',
            'deliverable': 'CFT Shift Attendance & Sign-off',
            'points': [
                'Operator / Line Supervisor explains shift run conditions',
                'Quality Inspector details failed dimensional limits',
                'Maintenance Engineer audits tool wear & parameters',
                'Process / Tooling Engineer evaluates drawing updates',
                'CFT Leader drives root-cause accountability'
            ]
        },
        {
            'num': '03',
            'title': 'Root Cause Diagnosis',
            'subtitle': 'Two-Track 5-Why Analysis',
            'icon': 'fas fa-network-wired',
            'color': '#8b5cf6',
            'badge': 'Deep Investigation',
            'tagline': 'Deep-dive inquiry into both defect creation and downstream escape.',
            'deliverable': 'Dual-Track 5-Why Diagnostic Canvas',
            'points': [
                'Track 1 (Occurrence Why): What machine/material variance caused defect?',
                'Track 2 (Outflow/Escape Why): Why did station inspection fail to catch it?',
                'Eliminates superficial excuses like "operator made a mistake"',
                'Uncovers systemic root causes in maintenance and tooling'
            ]
        },
        {
            'num': '04',
            'title': 'Countermeasure Tracking',
            'subtitle': 'CAPA Action Plan',
            'icon': 'fas fa-clipboard-check',
            'color': '#06b6d4',
            'badge': 'Closed-Loop Fix',
            'tagline': 'Rigorous execution of immediate containment & permanent engineering fixes.',
            'deliverable': 'Single-Owner Action Item & SLA Countdown',
            'points': [
                'Immediate containment: Machine stoppage & lot quarantine',
                'Permanent corrective action: Tool redesign or sensor interlock',
                'Every action assigned to one responsible person',
                'Target deadline tracking with automatic escalation alerts'
            ]
        },
        {
            'num': '05',
            'title': 'Standardization & Yokoten',
            'subtitle': 'Horizontal Deployment',
            'icon': 'fas fa-share-nodes',
            'color': '#10b981',
            'badge': 'Recurrence Prevention',
            'tagline': 'Locking in quality improvements so defects never repeat across lines.',
            'deliverable': 'SOP, FMEA, Control Plan & Yokoten Push',
            'points': [
                'Updates Standard Operating Procedures (SOP / OIS)',
                'Recalibrates Failure Mode & Effects Analysis (FMEA)',
                'Revises Control Plan inspection gates & checking frequencies',
                'Yokoten broadcast: Proactive deployment across sister machines'
            ]
        }
    ]

    modules = [
        {
            'id': 'log',
            'num': '1',
            'name': 'The Log',
            'badge': 'Capture at Source',
            'icon': 'fas fa-qrcode',
            'title': 'Digital Route Card & Scrap Entry',
            'desc': 'Log defective parts the second they are produced. Capture Part No., Machine, Shift, Operator, and Defect Mode with mandatory high-res photo proof.',
            'metric': '100% Traceability'
        },
        {
            'id': 'meeting',
            'num': '2',
            'name': 'The Meeting',
            'badge': 'Shop Floor Gemba',
            'icon': 'fas fa-handshake-simple',
            'title': 'CFT Attendance & Shift Review',
            'desc': 'Records daily attendance across Production, Quality, Maintenance, and Tooling. Enforces shift sign-offs directly at the physical Red Bin.',
            'metric': 'Zero Missed Stand-ups'
        },
        {
            'id': 'investigation',
            'num': '3',
            'name': 'The Investigation',
            'badge': 'Root Cause Engine',
            'icon': 'fas fa-brain',
            'title': 'Structured Two-Track 5-Why',
            'desc': 'Interactive diagnostic tree separating Occurrence Why from Escape Why to uncover the true machine, tooling, and sensor gaps.',
            'metric': 'Eliminates Recurrence'
        },
        {
            'id': 'action',
            'num': '4',
            'name': 'The Action List',
            'badge': 'CAPA Accountability',
            'icon': 'fas fa-list-check',
            'title': 'Countermeasure & SLA Tracker',
            'desc': 'Real-time action item Kanban board with single-owner accountability, target deadlines, and automated overdue alerts to plant managers.',
            'metric': 'Strict SLA Enforcement'
        },
        {
            'id': 'report',
            'num': '5',
            'name': 'The Report Card',
            'badge': 'Executive Analytics',
            'icon': 'fas fa-chart-pie',
            'title': 'Pareto (80/20) & Scrap Cost Trends',
            'desc': 'Executive dashboards showing top defect modes by 80/20 Pareto, Scrap Cost ($/₹) in Kg and Pcs, and shift-over-shift reduction trends.',
            'metric': '45% Cost Reduction'
        }
    ]

    two_track_cases = {
        'scenario': 'Manufacturing Defect Case Study (#RB-2026-1049)',
        'part': 'Precision Manufactured Component',
        'station': 'Production Station 4 - Primary Forming Line',
        'shift': 'Shift Stand-Up Review (Operator: Rajesh K. | Supervisor: Amit V.)',
        'occurrence_track': [
            {'step': 1, 'question': 'Why did the part deviate from specification?', 'answer': 'Process operating parameters drifted outside allowable control limits during the cycle.'},
            {'step': 2, 'question': 'Why did process parameters drift?', 'answer': 'Machine clamping and forming pressure fluctuated intermittently at the station.'},
            {'step': 3, 'question': 'Why did station pressure fluctuate?', 'answer': 'Contaminant particulates clogged the primary pressure regulation valve mechanism.'},
            {'step': 4, 'question': 'Why was there contamination in the system?', 'answer': 'The in-line fluid filter was torn and exceeded its operational lifespan.'},
            {'step': 5, 'question': 'Root Cause (Occurrence):', 'answer': 'Filter replacement was overdue because maintenance triggers were calendar-based rather than real-time machine cycle count based.'}
        ],
        'outflow_track': [
            {'step': 1, 'question': 'Why didn’t the line operator catch it immediately?', 'answer': 'In-process quality checks were scheduled as periodic batch sampling rather than continuous verification.'},
            {'step': 2, 'question': 'Why only periodic batch sampling?', 'answer': 'No automated in-line checking sensor or go/no-go fixture was installed at station discharge.'},
            {'step': 3, 'question': 'Why no in-line checking fixture at discharge?', 'answer': 'The station Control Plan did not flag this failure mode as a critical characteristic during the last review.'},
            {'step': 4, 'question': 'Why wasn’t it flagged in the Control Plan?', 'answer': 'Process FMEA (PFMEA) risk ratings had not been re-evaluated after the latest tooling and speed adjustments.'},
            {'step': 5, 'question': 'Root Cause (Outflow / Escape):', 'answer': 'Absence of an automated Poka-Yoke (mistake-proofing) sensor interlock to halt the station immediately upon defect occurrence.'}
        ],
        'countermeasures': [
            {
                'type': 'Immediate Containment',
                'action': 'Halted Station 4. Quarantined 450 finished units produced during the shift. 100% sorting and verification completed.',
                'owner': 'Quality Assurance Lead (V. Sharma)',
                'sla': 'Completed in 2 Hours',
                'status': 'Verified'
            },
            {
                'type': 'Permanent Corrective Action',
                'action': 'Flushed system reservoir, installed dual-core filtration with differential pressure sensor wired to PLC line-stop interlock.',
                'owner': 'Maintenance Engineering (P. Nair)',
                'sla': 'Target: 24 Hours',
                'status': 'In Progress'
            },
            {
                'type': 'Mistake-Proofing (Poka-Yoke)',
                'action': 'Installed automated in-line inspection sensor at station discharge to auto-eject and trigger immediate line stoppage.',
                'owner': 'Process & Tooling Engineering (S. Gupta)',
                'sla': 'Target: 48 Hours',
                'status': 'Scheduled'
            },
            {
                'type': 'Standardization & Yokoten',
                'action': 'Updated Process Control Plan, revised PFMEA risk scores, and broadcast Yokoten corrective action bulletin across all sister lines.',
                'owner': 'Quality Systems (M. Patel)',
                'sla': 'Target: 72 Hours',
                'status': 'Scheduled'
            }
        ]
    }

    cft_roles = [
        {
            'role': 'Production Operator / Supervisor',
            'icon': 'fas fa-user-gear',
            'color': '#3b82f6',
            'duty': 'Explains what happened during the production run, shift anomalies, and operating conditions.'
        },
        {
            'role': 'Quality Inspector',
            'icon': 'fas fa-clipboard-check',
            'color': '#10b981',
            'duty': 'Explains which specification, tolerance, or dimensional boundary failed inspection.'
        },
        {
            'role': 'Maintenance Engineer',
            'icon': 'fas fa-wrench',
            'color': '#f59e0b',
            'duty': 'Checks equipment wear, hydraulic pressures, thermal cycles, and pneumatic drifts.'
        },
        {
            'role': 'Process / Tooling Engineer',
            'icon': 'fas fa-compass-drafting',
            'color': '#8b5cf6',
            'duty': 'Checks tooling clearances, cutter wear limits, drawing tolerances, and CAD/CAM models.'
        },
        {
            'role': 'CFT Leader',
            'icon': 'fas fa-award',
            'color': '#ef4444',
            'duty': 'Chairs the stand-up review, enforces 5-Why discipline, and assigns single-point CAPA owners.'
        }
    ]

    comparison_rows = [
        {
            'aspect': 'Defect Logging & Route Cards',
            'paper': 'Paper defect slips get lost, oil-stained, or damaged on the shop floor.',
            'digital': 'All route cards and scrap entries are logged digitally via barcode/tablet and permanently stored.'
        },
        {
            'aspect': 'Daily Review Stand-Up',
            'paper': 'CFT members skip or arrive late; no physical record or proof of review attendance.',
            'digital': 'Digital biometric/PIN shift attendance tracks Operator, Maintenance, Quality & CFT Leader.'
        },
        {
            'aspect': 'Root Cause Discipline',
            'paper': 'Superficial excuses written on whiteboards ("Operator error") without depth.',
            'digital': 'Enforced Two-Track 5-Why (Occurrence + Escape) with photo and sensor validation.'
        },
        {
            'aspect': 'Countermeasure & CAPA SLA',
            'paper': 'Actions written on whiteboards and forgotten until customer audits.',
            'digital': 'Automated workflow with single ownership, SLA countdown timers, and overdue escalation alerts.'
        },
        {
            'aspect': 'Scrap Cost Visibility',
            'paper': 'End-of-month manual Excel reconciliations with high latency and inaccurate scrap totals.',
            'digital': 'Instant real-time 80/20 Pareto charts, scrap cost by $/₹/Kg/Pcs, and shift trend heatmaps.'
        },
        {
            'aspect': 'Sister Line Recurrence (Yokoten)',
            'paper': 'Same defect repeats across shifts and sister machines because fixes are isolated.',
            'digital': 'Quality Flash Reports and Yokoten push broadcast certified countermeasures plant-wide.'
        }
    ]

    context = {
        'title': 'Red Bin System (TPS) | Zero Defect Escapes & Closed-Loop Scrap Analytics',
        'product': redbin_product,
        'all_products': all_products,
        'pillars': pillars,
        'modules': modules,
        'two_track_cases': two_track_cases,
        'cft_roles': cft_roles,
        'advantages': RED_BIN_ADVANTAGES,
        'comparison_rows': comparison_rows,
    }
    return render(request, 'redbin_detail.html', context)


# ==================== 3. PRODUCTS CATALOG VIEW ====================
def products(request):
    """
    Full Products & Services showcase:
    Displays all platforms with category filtering, search, and links to their detail pages.
    """
    context = {
        'title': 'Products & Services | Digital Transformation Platform',
        'products': PRODUCTS_CATALOG,
    }
    return render(request, 'products.html', context)


# ==================== 3. DEDICATED 4M PRODUCT VIEW ====================
def four_m_detail(request):
    """
    Complete, standalone 4M Change Management Platform page:
    Displays the entire original 4M experience (Man, Machine, Material, Method,
    Workflow Journey, Role Workspaces, Management Visibility, and Traceability).
    """
    pillars = [
        {
            'id': 'man',
            'title': 'Man',
            'subtitle': 'Personnel & Skill Matrix',
            'icon': 'fas fa-user-check',
            'color': '#0284c7',
            'image': 'images/pillar_man.jpg',
            'major_point': 'Automated skill matrix interlocks and digital OJT verification ensure only certified, verified operators are deployed to safety- and quality-critical workstations.',
            'impact': 'Zero Uncertified Manning'
        },
        {
            'id': 'machine',
            'title': 'Machine',
            'subtitle': 'Equipment, Tooling & Parameters',
            'icon': 'fas fa-gear',
            'color': '#059669',
            'image': 'images/pillar_machine.jpg',
            'major_point': 'Strict parameter offset governance and mandatory First-Off measurement approvals prevent unverified machine setting and tooling drifts.',
            'impact': 'Stable Process Parameters'
        },
        {
            'id': 'material',
            'title': 'Material',
            'subtitle': 'Raw Material & Batch Traceability',
            'icon': 'fas fa-boxes-stacked',
            'color': '#0369a1',
            'image': 'images/pillar_material.jpg',
            'major_point': 'Digital supplier COA validation and lot-to-part traceability enable instant containment and quarantine of suspect raw material batches.',
            'impact': '100% Lot Lineage'
        },
        {
            'id': 'method',
            'title': 'Method',
            'subtitle': 'SOP, Sequence & Quality Gates',
            'icon': 'fas fa-clipboard-check',
            'color': '#15803d',
            'image': 'images/pillar_method.jpg',
            'major_point': 'Workstation digital SOP revision push and sequential assembly interlocks enforce standardized execution aligned with PFMEA and Control Plans.',
            'impact': 'Standardized Execution'
        }
    ]

    workflow_stages = [
        {
            'step': '01',
            'title': 'Request & Risk Grading',
            'icon': 'fas fa-file-pen',
            'role': 'Operator / Line Leader',
            'desc': 'Log the 4M trigger directly from line terminals with automated customer-aligned risk grading.',
            'deliverable': 'Digital 4M Ticket & Risk Rating'
        },
        {
            'step': '02',
            'title': 'Multi-Tier Approval Routing',
            'icon': 'fas fa-route',
            'role': 'Production, QA & Maintenance',
            'desc': 'Dynamic parallel routing to designated approvers with SLA timer escalations to eliminate bottlenecks.',
            'deliverable': 'Multi-Department Sign-off Matrix'
        },
        {
            'step': '03',
            'title': 'Execution & Digital Checksheet',
            'icon': 'fas fa-list-check',
            'role': 'Line Supervisor & Maintenance',
            'desc': 'Interactive digital verification checksheets enforcing mandatory photo evidence and operator sign-offs.',
            'deliverable': 'Executed Checksheet & Verification Log'
        },
        {
            'step': '04',
            'title': 'QA First-Piece & Customer PCN',
            'icon': 'fas fa-clipboard-check',
            'role': 'Quality Head & Customer Liaison',
            'desc': 'First-off physical inspection, dimensional verification, and automated Customer PCN dispatch.',
            'deliverable': 'First-Piece Approval & Customer PCN'
        },
        {
            'step': '05',
            'title': 'Standardization & Archival',
            'icon': 'fas fa-box-archive',
            'role': 'Quality Systems & Plant Admin',
            'desc': 'Automatic update triggers for Control Plans, PFMEA, and SOP masters with immutable audit trails.',
            'deliverable': 'Closed Change Certificate & Audit Log'
        }
    ]

    role_workspaces = [
        {
            'role_id': 'operator',
            'name': 'Line Operator',
            'badge': 'Shop Floor',
            'icon': 'fas fa-hard-hat',
            'color': '#3b82f6',
            'focus': 'Rapid Change Trigger & Guided Execution',
            'features': [
                '1-Click 4M change trigger on tablet/touchscreen',
                'Visual step-by-step digital checksheets with photo validation',
                'Real-time Skill Badge validation and OJT task checklists',
                'Immediate alert dispatch to shift supervisor upon parameter breach'
            ]
        },
        {
            'role_id': 'supervisor',
            'name': 'Shift Supervisor',
            'badge': 'Line Readiness',
            'icon': 'fas fa-user-tie',
            'color': '#8b5cf6',
            'focus': 'Shift 4M Control & Line Clearance',
            'features': [
                'Line-wise live 4M status board and shift clearance checklist',
                'Operator skill matrix cross-check before shift kickoff',
                'Temporary change expiration timer and reversion alerts',
                'Instant approval inbox on mobile/desktop'
            ]
        },
        {
            'role_id': 'qa',
            'name': 'Quality Assurance (QA)',
            'badge': 'Risk & Compliance',
            'icon': 'fas fa-shield-halved',
            'color': '#06b6d4',
            'focus': 'Validation, First-Piece Clearance & PCN',
            'features': [
                'Multi-criteria Risk Assessment Matrix (FMEA linked)',
                'First-Piece dimensional study (CMM/Gauge upload)',
                'Customer Process Change Notification (PCN) generator',
                'Root-cause tracking for unnotified change attempts'
            ]
        },
        {
            'role_id': 'leadership',
            'name': 'Plant Head & Leadership',
            'badge': 'Executive Cockpit',
            'icon': 'fas fa-chart-line',
            'color': '#10b981',
            'focus': 'Traceability, SLA Queues & Audit Readiness',
            'features': [
                'Real-time SLA Aging Queues (>24h / >48h bottleneck monitor)',
                'Cross-plant 4M change frequency & supplier risk heatmap',
                'Single-click IATF 16949 / OEM customer audit export package',
                'ROI impact metrics on defect prevention and rework reduction'
            ]
        }
    ]

    context = {
        'title': '4M Change Management Platform | NL Technologies',
        'pillars': pillars,
        'workflow_stages': workflow_stages,
        'role_workspaces': role_workspaces,
        'product': get_product_by_slug('4m'),
    }

    return render(request, 'four_m_detail.html', context)


# ==================== 4. DEDICATED DOJO 2.0 VIEW ====================
def dojo_detail(request):
    """
    Complete, standalone DOJO 2.0 Solution Platform page (integrated from Dojo_Website-main):
    Displays the 4 Pillars of DOJO 2.0, V Train 3M Focus Areas, 9 Key Features,
    Live Dashboards, and Platform Capabilities.
    """
    dashboards = [
        {
            'title': 'Management Review',
            'image': 'images/review1.jpg'
        },
        {
            'title': 'Advance Manpower',
            'image': 'images/man1.jpg'
        },
        {
            'title': 'Skills and Level',
            'image': 'images/skill1.jpg'
        },
        {
            'title': 'Process Dojo',
            'image': 'images/dash1.jpg'
        },
        {
            'title': 'Machine',
            'image': 'images/machine1.jpg'
        },
        {
            'title': 'Training',
            'image': 'images/dash1.jpg'
        }
    ]

    key_features = [
        'AI Based Analytics and Trend Analysis',
        'Comprehensive Dashboards for HQ, Factories and Departments',
        'Realtime Visibility of Skills, Training Plans and Improvements',
        'IoT enabled connectivity between Man, Machine, Material and Methods',
        'Systematic Training and Realtime improvements',
        'Integration with AI Camera, Biometric System, Machines and Tools',
        'Realtime Alerts & Notifications',
        'Code developed with Latest programming platforms - Python, React & Django',
        'Cloud and Onsite hosting options'
    ]

    features = [
        'IoT Enabled',
        'AI Enabled',
        '4M Approach',
        'AR/VR Modules',
        'Interactive Dashboards',
        'Effective Reports',
        'Real time Monitoring',
        'Digital Response Testing'
    ]

    modules = [
        'Man Module',
        'Machine Module',
        'Test Module',
        'Training Module',
        '4M Change Module',
        'Red Bin module'
    ]

    context = {
        'title': 'NL DOJO 2.0 Solution - V Train Platform | NL Technologies',
        'product': get_product_by_slug('dojo-2-0'),
        'key_features': key_features,
        'features': features,
        'modules': modules,
        'dashboards': dashboards,
    }

    return render(request, 'dojo_detail.html', context)


# ==================== 5. MARKETING & SALES CRM VIEW ====================
def crm_detail(request):
    """
    Renders the dedicated Sales & Marketing CRM platform page.
    Features:
    - Centralized CRM communication & intelligence hub
    - Strategic Advantages (Account Management, Opportunity, Eagle Eye, Lead Mgmt, Cross-sell, Conversion)
    - What We Do (Dashboard, Snapshot, Digital Work Space, Reports, Sales Heatmap, Sales Automation)
    - 6 Core Capabilities (Account, Opportunity, Lead, Workspace Automation, Funnel, Activity)
    - 3-Tier Comparison Matrix (Basic, Standard, Pro)
    """
    advantages = [
        {
            'title': 'Strategic Account Management',
            'desc': 'Consolidate 360-degree customer records, contact hierarchies, communication histories, and commercial agreements into a unified enterprise ledger.',
            'image': 'images/crm/customer.png',
            'badge': 'Account 360',
            'icon': 'fas fa-building-user'
        },
        {
            'title': 'Enhanced Opportunity Management',
            'desc': 'Track high-stakes deal milestones, stage-gate progressions, win probabilities, and dynamic quotation revisions with real-time stakeholder visibility.',
            'image': 'images/crm/opportunity.png',
            'badge': 'Deal Velocity',
            'icon': 'fas fa-bullseye'
        },
        {
            'title': 'Eagle Eye View of Future Sales',
            'desc': 'Predictive revenue forecasting, quota tracking, and multi-quarter revenue pipeline projections powered by empirical conversion modeling.',
            'image': 'images/crm/eagleeye.png',
            'badge': 'Pipeline Intelligence',
            'icon': 'fas fa-binoculars'
        },
        {
            'title': 'Effective Lead Management',
            'desc': 'Capture, qualify, score, and automatically dispatch inbound inquiries from web portals, RFQs, partner referrals, and trade exhibitions.',
            'image': 'images/crm/business.png',
            'badge': 'Zero Lead Leakage',
            'icon': 'fas fa-filter-circle-dollar'
        },
        {
            'title': 'Hassle-Free Cross-Sell & Up-Sell',
            'desc': 'Identify untapped customer expansion opportunities, tooling reorders, maintenance service contracts, and platform module upgrades.',
            'image': 'images/crm/upsell.png',
            'badge': 'Customer LTV Lift',
            'icon': 'fas fa-arrow-trend-up'
        },
        {
            'title': 'Highest Conversion Rates',
            'desc': 'Eliminate proposal bottlenecks, synchronize sales follow-ups, and empower closing reps with intelligent contextual insights.',
            'image': 'images/crm/conversion.png',
            'badge': 'Conversion Booster',
            'icon': 'fas fa-chart-line'
        },
    ]

    what_we_do = [
        {
            'title': 'Interactive Dashboard',
            'desc': 'A dynamic command hub displaying real-time revenue telemetry, conversion velocity, deal volume, and key performance indicators.',
            'image': 'images/crm/dashboard.png',
            'icon': 'fas fa-gauge-high'
        },
        {
            'title': 'Executive Snapshot',
            'desc': 'Instant static multi-dimensional view of sales accounts, quotas, and stage distribution at any exact moment in time.',
            'image': 'images/crm/snapshot.png',
            'icon': 'fas fa-camera'
        },
        {
            'title': 'Digital Work Space',
            'desc': 'A unified collaborative hub connecting field reps, account executives, and estimation engineers for seamless remote collaboration.',
            'image': 'images/crm/digispace.png',
            'icon': 'fas fa-laptop-code'
        },
        {
            'title': 'Automated Reports',
            'desc': 'Concise executive insights, periodic sales performance analytics, conversion ratios, and pipeline aging breakdown.',
            'image': 'images/crm/report.png',
            'icon': 'fas fa-chart-pie'
        },
        {
            'title': 'Sales Location Heatmap',
            'desc': 'Geospatial visualization spotlighting sales velocity, regional territory penetration, and geographic customer density.',
            'image': 'images/crm/heatmap.png',
            'icon': 'fas fa-map-location-dot'
        },
        {
            'title': 'Sales Automation',
            'desc': 'Intelligent automated follow-up sequences, SLA reminders, quote generation, and task dispatching that drive revenue velocity.',
            'image': 'images/crm/salesauto.png',
            'icon': 'fas fa-robot'
        },
    ]

    core_features = [
        {
            'title': 'Account Management',
            'desc': 'Manage enterprise customer accounts with multi-contact mapping, historical orders, and organizational hierarchies.',
            'icon': 'fas fa-id-card-clip'
        },
        {
            'title': 'Opportunity Management',
            'desc': 'Track deal progression through customized stage funnels with probability multipliers and close date tracking.',
            'icon': 'fas fa-crosshairs'
        },
        {
            'title': 'Lead Management',
            'desc': 'Streamline lead capture, automated lead scoring, qualification criteria, and frictionless handoffs to sales reps.',
            'icon': 'fas fa-user-plus'
        },
        {
            'title': 'Workspace Automation',
            'desc': 'Automate administrative overhead, reminders, SLA notifications, and deal approval workflows.',
            'icon': 'fas fa-gears'
        },
        {
            'title': 'Funnel Management',
            'desc': 'Visualize pipeline bottlenecks, deal drop-off rates, and funnel velocity across all product segments.',
            'icon': 'fas fa-filter'
        },
        {
            'title': 'Activity Management',
            'desc': 'Coordinate schedules, client meetings, customer demo calls, and task follow-ups with calendar sync.',
            'icon': 'fas fa-calendar-check'
        },
    ]

    tier_plans = [
        {
            'name': 'Basic',
            'badge': 'Essential Pipeline',
            'tagline': 'Ideal for emerging sales teams seeking structured pipeline & lead control.',
            'is_popular': False,
            'features': [
                'Opportunity Management',
                'Funnel Management',
                'Data Import / Export (CSV, Excel)',
                'Project & Task Management',
                'Business Card Scanning & Capture',
                'Lead Capture & Tracking',
                'Follow-ups & Reminder Notifications',
                'Executive Reports & Summaries',
                'Real-Time Dashboard'
            ]
        },
        {
            'name': 'Standard',
            'badge': 'Most Popular',
            'tagline': 'Engineered for growing B2B manufacturing and commercial sales operations.',
            'is_popular': True,
            'features': [
                'All Basic Capabilities Included',
                'Comprehensive Account Management',
                'Sales Budgeting & Quota Tracking',
                'Activity & Schedule Management',
                'Quote Generation & Revision History',
                'Social Media & Communication Sync',
                'Product & Price Book Management',
                'Calendar & Email Synchronization',
                'Multi-Dimensional Snapshot Views',
                'Advanced Custom Reporting Engine'
            ]
        },
        {
            'name': 'Pro Enterprise',
            'badge': 'Advanced Enterprise',
            'tagline': 'Full enterprise commercial intelligence with geospatial heatmaps & automated PDCA.',
            'is_popular': False,
            'features': [
                'All Standard Capabilities Included',
                'Strategic Account Org Mapping',
                'Comprehensive Task & Activity PDCA',
                'Target & Quota Achievement Tracking',
                'Month-wise Business Revenue Planning',
                'Custom Workflow Automation & Triggers',
                'Location Heatmaps & Geospatial Analytics',
                'Multi-Level Approval Hierarchies',
                'Custom API & ERP Integration',
                'Dedicated Account Manager & SLA'
            ]
        }
    ]

    related_products = [p for p in PRODUCTS_CATALOG if p['slug'] in ('4m', 'dojo-2-0', 'qms', 'apqp')]

    context = {
        'title': 'Sales & Marketing CRM Platform | Enterprise Customer Intelligence Suite',
        'product': get_product_by_slug('crm'),
        'advantages': advantages,
        'what_we_do': what_we_do,
        'core_features': core_features,
        'tier_plans': tier_plans,
        'related_products': related_products,
    }
    return render(request, 'crm_detail.html', context)


# ==================== 6. WAREHOUSE MANAGEMENT (WMS) VIEW ====================
def wms_detail(request):
    """
    Renders the dedicated Warehouse Management System (WMS) platform page.
    Features from C:\\Python_work\\WMS\\wmspro:
    - Overview & Hero Banner with stats
    - 'Speak to an Expert Today' action banner
    - 6 Core Warehouse Services (Receiving, Put-away, Storage, Picking, Packing, Shipping)
    - 5 Detailed Operational Workflows (Receiving, Putaway, Picking, Packing, Dispatch)
    - Auto-ID Hardware Integration (Barcode RF guns, RFID Portals, ERP connectors)
    - Embedded System Video Walkthrough (wms.mp4)
    - Interactive 'Book a Live Demo' Form (Saves to database & triggers email alert)
    - Direct Contact / Inquiry Form
    """
    if request.method == 'POST':
        form_type = request.POST.get('form_type', 'book_demo')
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone', '')

        if form_type == 'book_demo':
            country = request.POST.get('country', '')
            date = request.POST.get('date', '')
            time_slots = request.POST.getlist('time_slots')
            slots_str = ", ".join(time_slots) if time_slots else request.POST.get('time_slots', 'Not specified')
            notes = request.POST.get('notes', '')

            if name and email and date:
                demo_msg = (
                    f"WMS Live Demo Booking Request\n\n"
                    f"Name: {name}\n"
                    f"Email: {email}\n"
                    f"Phone: {phone}\n"
                    f"Country/Region: {country}\n"
                    f"Preferred Date: {date}\n"
                    f"Preferred Time Slots: {slots_str}\n"
                    f"Warehouse Details / Notes:\n{notes or 'None provided'}"
                )
                ContactMessage.objects.create(
                    name=name,
                    company_name=f"{country} (WMS Demo Booking)",
                    email=email,
                    phone=phone,
                    message=demo_msg
                )

                try:
                    email_msg = EmailMessage(
                        subject=f"New WMS Live Demo Booking from {name}",
                        body=demo_msg,
                        from_email='contactus@dojo2o.com',
                        to=['monika.sai@nltecsolutions.com'],
                        bcc=['contactus@dojo2o.com'],
                        headers={'Reply-To': email}
                    )
                    email_msg.send(fail_silently=True)
                except Exception as e:
                    print(f"Demo notification email error: {e}")

                messages.success(request, f"Thank you, {name}! Your WMS live demo request for {date} ({slots_str}) has been scheduled. Our team will contact you shortly.")
                return redirect(f"{reverse('smart_anton_app:wms_detail')}#book-demo")
            else:
                messages.error(request, "Please fill in all required fields (Name, Email, Date).")
                return redirect(f"{reverse('smart_anton_app:wms_detail')}#book-demo")

        elif form_type == 'contact':
            subject_input = request.POST.get('subject', 'WMS Contact Inquiry')
            message_text = request.POST.get('message', '')

            if name and email and message_text:
                full_body = (
                    f"WMS Direct Inquiry\n\n"
                    f"Name: {name}\n"
                    f"Email: {email}\n"
                    f"Subject: {subject_input}\n\n"
                    f"Message:\n{message_text}"
                )
                ContactMessage.objects.create(
                    name=name,
                    company_name="WMS Direct Inquiry",
                    email=email,
                    phone=phone,
                    message=full_body
                )

                try:
                    email_msg = EmailMessage(
                        subject=f"WMS Inquiry: {subject_input} (from {name})",
                        body=full_body,
                        from_email='contactus@dojo2o.com',
                        to=['monika.sai@nltecsolutions.com'],
                        bcc=['contactus@dojo2o.com'],
                        headers={'Reply-To': email}
                    )
                    email_msg.send(fail_silently=True)
                except Exception as e:
                    print(f"Inquiry email error: {e}")

                messages.success(request, f"Thank you, {name}! Your message has been received. Our warehouse logistics team will get back to you promptly.")
                return redirect(f"{reverse('smart_anton_app:wms_detail')}#contact")
            else:
                messages.error(request, "Please fill in all required fields.")
                return redirect(f"{reverse('smart_anton_app:wms_detail')}#contact")

    product = get_product_by_slug('wms')
    context = {
        'title': 'Warehouse Management (WMS) | NL Technologies Platform',
        'product': product,
        'all_products': PRODUCTS_CATALOG,
    }
    return render(request, 'wms_detail.html', context)


# ==================== 7. DYNAMIC PRODUCT DETAIL VIEW (For Future Products) ====================
def product_detail(request, slug):
    """
    Renders the dedicated product page for any slug.
    If the slug is '4m', it redirects directly to four_m_detail.
    If the slug is 'dojo-2-0', it redirects directly to dojo_detail.
    If the slug is 'crm', it redirects directly to crm_detail.
    If the slug is 'wms', it redirects directly to wms_detail.
    If a custom template exists (templates/products/{slug}.html), it renders that.
    Otherwise, it renders the branded product_single.html showcase template.
    """
    if slug in ('redbin', 'red-bin', 'red_bin'):
        return redirect('smart_anton_app:redbin_detail')
    if slug == '4m':
        return redirect('smart_anton_app:four_m_detail')
    if slug in ('dojo-2-0', 'dojo', 'dojo2'):
        return redirect('smart_anton_app:dojo_detail')
    if slug in ('crm', 'marketing-crm', 'sales-crm'):
        return redirect('smart_anton_app:crm_detail')
    if slug in ('wms', 'warehouse', 'warehouse-management'):
        return redirect('smart_anton_app:wms_detail')

    product = get_product_by_slug(slug)
    if not product:
        raise Http404("Product platform not found.")

    custom_template = f"products/{slug}.html"
    try:
        get_template(custom_template)
        template_to_render = custom_template
    except TemplateDoesNotExist:
        template_to_render = 'product_single.html'

    # Get related products
    related_products = [p for p in PRODUCTS_CATALOG if p['slug'] != slug and p['category'] == product['category']]
    if not related_products:
        related_products = [p for p in PRODUCTS_CATALOG if p['slug'] != slug][:3]

    context = {
        'title': f"{product['title']} | NL Technologies Platform",
        'product': product,
        'related_products': related_products,
        'all_products': PRODUCTS_CATALOG,
    }
    return render(request, template_to_render, context)


# ==================== 5. CONTACT VIEW ====================
def contact_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        company_name = request.POST.get('company_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        message = request.POST.get('message')

        if name and email and message:
            ContactMessage.objects.create(
                name=name,
                company_name=company_name,
                email=email,
                phone=phone,
                message=message
            )

            subject = f"New Contact Form Submission from {name}"
            body = (
                f"Name: {name}\n"
                f"Company: {company_name or 'N/A'}\n"
                f"Email: {email}\n"
                f"Phone: {phone or 'N/A'}\n\n"
                f"Message:\n{message}"
            )

            try:
                email_msg = EmailMessage(
                    subject=subject,
                    body=body,
                    from_email='contactus@dojo2o.com',
                    to=['monika.sai@nltecsolutions.com'],
                    bcc=['contactus@dojo2o.com'],
                    headers={'Reply-To': email}
                )
                email_msg.send(fail_silently=False)
                messages.success(request, "Your message has been submitted.")
            except Exception as e:
                messages.error(request, f"Message saved, but email not sent: {e}")

            return redirect('smart_anton_app:contact')
        else:
            messages.error(request, "Please fill in all required fields.")

    return render(request, 'contact.html')


# ==================== 6. EMAIL HELPER ====================
def send_email(sender_email, sender_password, recipient_email, subject, body):
    try:
        smtp_server = "mail.dojo2o.com"
        smtp_port = 465

        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = recipient_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        server = smtplib.SMTP_SSL(smtp_server, smtp_port)
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, recipient_email, msg.as_string())
        server.quit()

        print(f"✅ Email sent successfully to {recipient_email}")
    except smtplib.SMTPRecipientsRefused:
        print(f"❌ Recipient address rejected: {recipient_email} — check if it exists.")
    except smtplib.SMTPAuthenticationError:
        print("❌ Authentication failed — check email and password.")
    except Exception as e:
        print(f"❌ Error: {e}")


# ==================== 7. PWA SERVICE WORKER & MANIFEST ====================
def service_worker(request):
    """
    Serves sw.js with Service-Worker-Allowed header set to '/'
    so the Service Worker controls the entire domain scope.
    """
    sw_file = settings.BASE_DIR / 'static' / 'js' / 'sw.js'
    try:
        with open(sw_file, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        raise Http404("Service worker file not found")

    response = HttpResponse(content, content_type='application/javascript; charset=utf-8')
    response['Service-Worker-Allowed'] = '/'
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    return response


def manifest_json(request):
    """
    Serves manifest.json with the standard PWA mime type.
    """
    manifest_file = settings.BASE_DIR / 'static' / 'manifest.json'
    try:
        with open(manifest_file, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        raise Http404("Manifest file not found")

    response = HttpResponse(content, content_type='application/manifest+json; charset=utf-8')
    response['Cache-Control'] = 'public, max-age=86400'
    return response

