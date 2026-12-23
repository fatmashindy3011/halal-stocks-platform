"""Initial seed database of global and regional companies/assets for search, browsing, and Shariah screening.
Opening any company in the platform performs live screening via Yahoo Finance.
"""

SEED_COMPANIES = [
    # ---------- Technology, Software & Semiconductors (US) ----------
    {
        "symbol": "AAPL", "name": "Apple Inc.", "name_ar": "أبل",
        "asset_type": "Stock", "sector": "Technology", "sector_ar": "التكنولوجيا",
        "industry": "Consumer Electronics", "market": "NASDAQ", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "شركة عالمية رائدة في الأجهزة الذكية (آيفون، ماك، آيباد) والخدمات الرقمية."
    },
    {
        "symbol": "MSFT", "name": "Microsoft Corporation", "name_ar": "مايكروسوفت",
        "asset_type": "Stock", "sector": "Technology", "sector_ar": "التكنولوجيا",
        "industry": "Software - Infrastructure", "market": "NASDAQ", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "عملاق البرمجيات والحوسبة السحابية (Azure) وحلول الذكاء الاصطناعي."
    },
    {
        "symbol": "NVDA", "name": "NVIDIA Corporation", "name_ar": "إنفيديا",
        "asset_type": "Stock", "sector": "Technology", "sector_ar": "التكنولوجيا",
        "industry": "Semiconductors", "market": "NASDAQ", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "الرائدة عالميًا في معالجات الرسوميات ورقائق الذكاء الاصطناعي ومراكز البيانات."
    },
    {
        "symbol": "GOOGL", "name": "Alphabet Inc.", "name_ar": "ألفابت (جوجل)",
        "asset_type": "Stock", "sector": "Communication Services", "sector_ar": "الاتصالات والإنترنت",
        "industry": "Internet Content & Information", "market": "NASDAQ", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "الشركة الأم لجوجل ويوتيوب وأندرويد وخدمات الحوسبة السحابية."
    },
    {
        "symbol": "META", "name": "Meta Platforms Inc.", "name_ar": "ميتا بلاتفورمز",
        "asset_type": "Stock", "sector": "Communication Services", "sector_ar": "الاتصالات والإنترنت",
        "industry": "Internet Content & Information", "market": "NASDAQ", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "مالكة منصات فيسبوك وإنستغرام وواتساب وتقنيات الواقع الافتراضي."
    },
    {
        "symbol": "AVGO", "name": "Broadcom Inc.", "name_ar": "برودكوم",
        "asset_type": "Stock", "sector": "Technology", "sector_ar": "التكنولوجيا",
        "industry": "Semiconductors", "market": "NASDAQ", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "شركة متخصصة في تصميم أشباه الموصلات وحلول البنية التحتية السحابية."
    },
    {
        "symbol": "AMD", "name": "Advanced Micro Devices", "name_ar": "إيه إم دي",
        "asset_type": "Stock", "sector": "Technology", "sector_ar": "التكنولوجيا",
        "industry": "Semiconductors", "market": "NASDAQ", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "مطوّر رئيسي لمعالجات الحواسيب والخوادم ورقائق الذكاء الاصطناعي."
    },
    {
        "symbol": "TSM", "name": "Taiwan Semiconductor (TSMC)", "name_ar": "تي إس إم سي",
        "asset_type": "Stock", "sector": "Technology", "sector_ar": "التكنولوجيا",
        "industry": "Semiconductors", "market": "NYSE", "country": "تايوان",
        "expected_status": "halal",
        "description_ar": "أكبر مصنع مستقل للرقائق الإلكترونية وأشباه الموصلات في العالم."
    },
    {
        "symbol": "ADBE", "name": "Adobe Inc.", "name_ar": "أدوبي",
        "asset_type": "Stock", "sector": "Technology", "sector_ar": "التكنولوجيا",
        "industry": "Software - Application", "market": "NASDAQ", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "رائدة برمجيات التصميم الإبداعي وإدارة المستندات الرقمية."
    },
    {
        "symbol": "CRM", "name": "Salesforce Inc.", "name_ar": "سيلزفورس",
        "asset_type": "Stock", "sector": "Technology", "sector_ar": "التكنولوجيا",
        "industry": "Software - Application", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "المنصة العالمية الأولى لإدارة علاقات العملاء (CRM) السحابية."
    },
    {
        "symbol": "ORCL", "name": "Oracle Corporation", "name_ar": "أوراكل",
        "asset_type": "Stock", "sector": "Technology", "sector_ar": "التكنولوجيا",
        "industry": "Software - Infrastructure", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "doubtful",
        "description_ar": "شركة قواعد بيانات وحلول مؤسسية وحوسبة سحابية (تحتاج لمراجعة نسبة الديون)."
    },
    {
        "symbol": "INTC", "name": "Intel Corporation", "name_ar": "إنتل",
        "asset_type": "Stock", "sector": "Technology", "sector_ar": "التكنولوجيا",
        "industry": "Semiconductors", "market": "NASDAQ", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "شركة أمريكية عريقة لتصميم وتصنيع المعالجات الدقيقة ومراكز البيانات."
    },
    {
        "symbol": "QCOM", "name": "Qualcomm Incorporated", "name_ar": "كوالكوم",
        "asset_type": "Stock", "sector": "Technology", "sector_ar": "التكنولوجيا",
        "industry": "Semiconductors", "market": "NASDAQ", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "رائدة في رقائق الهواتف الذكية وتقنيات الجيل الخامس 5G."
    },
    {
        "symbol": "CSCO", "name": "Cisco Systems Inc.", "name_ar": "سيسكو",
        "asset_type": "Stock", "sector": "Technology", "sector_ar": "التكنولوجيا",
        "industry": "Communication Equipment", "market": "NASDAQ", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "رائدة في معدات الشبكات والأمن السيبراني والاتصالات المؤسسية."
    },
    {
        "symbol": "TXN", "name": "Texas Instruments", "name_ar": "تكساس إنسترومنتس",
        "asset_type": "Stock", "sector": "Technology", "sector_ar": "التكنولوجيا",
        "industry": "Semiconductors", "market": "NASDAQ", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "تصنيع الرقائق التناظرية والمعالجات المدمجة للسيارات والصناعة."
    },
    {
        "symbol": "NOW", "name": "ServiceNow Inc.", "name_ar": "سيرفس ناو",
        "asset_type": "Stock", "sector": "Technology", "sector_ar": "التكنولوجيا",
        "industry": "Software - Application", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "منصة سحابية لأتمتة سير العمل وإدارة تقنية المعلومات للمؤسسات."
    },
    {
        "symbol": "SHOP", "name": "Shopify Inc.", "name_ar": "شوبيفاي",
        "asset_type": "Stock", "sector": "Technology", "sector_ar": "التكنولوجيا",
        "industry": "Software - Application", "market": "NYSE", "country": "كندا",
        "expected_status": "halal",
        "description_ar": "منصة عالمية لإنشاء وإدارة المتاجر الإلكترونية والتجارة الرقمية."
    },
    {
        "symbol": "UBER", "name": "Uber Technologies Inc.", "name_ar": "أوبر",
        "asset_type": "Stock", "sector": "Technology", "sector_ar": "التكنولوجيا",
        "industry": "Software - Application", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "منصة النقل التشاركي وخدمات التوصيل واللوجستيات الذكية."
    },
    {
        "symbol": "ASML", "name": "ASML Holding N.V.", "name_ar": "إيه إس إم إل",
        "asset_type": "Stock", "sector": "Technology", "sector_ar": "التكنولوجيا",
        "industry": "Semiconductor Equipment", "market": "NASDAQ", "country": "هولندا",
        "expected_status": "halal",
        "description_ar": "المُصنّع الحصري عالميًا لأنظمة الطباعة الضوئية المتقدمة للرقائق."
    },
    {
        "symbol": "SAP", "name": "SAP SE", "name_ar": "إس إيه بي",
        "asset_type": "Stock", "sector": "Technology", "sector_ar": "التكنولوجيا",
        "industry": "Software - Application", "market": "NYSE", "country": "ألمانيا",
        "expected_status": "halal",
        "description_ar": "عملاق برمجيات تخطيط موارد المؤسسات (ERP) والحوسبة السحابية."
    },

    # ---------- Healthcare & Pharmaceuticals ----------
    {
        "symbol": "JNJ", "name": "Johnson & Johnson", "name_ar": "جونسون آند جونسون",
        "asset_type": "Stock", "sector": "Healthcare", "sector_ar": "الرعاية الصحية",
        "industry": "Drug Manufacturers - General", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "شركة عالمية رائدة في الأدوية والتقنيات والأجهزة الطبية."
    },
    {
        "symbol": "LLY", "name": "Eli Lilly and Company", "name_ar": "إيلي ليلي",
        "asset_type": "Stock", "sector": "Healthcare", "sector_ar": "الرعاية الصحية",
        "industry": "Drug Manufacturers - General", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "إحدى أكبر شركات الأدوية في العالم ومتخصصة في علاجات السكري والأورام."
    },
    {
        "symbol": "PFE", "name": "Pfizer Inc.", "name_ar": "فايزر",
        "asset_type": "Stock", "sector": "Healthcare", "sector_ar": "الرعاية الصحية",
        "industry": "Drug Manufacturers - General", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "شركة أدوية ولقاحات عالمية ذات محفظة علاجية متنوعة."
    },
    {
        "symbol": "ABBV", "name": "AbbVie Inc.", "name_ar": "أبفي",
        "asset_type": "Stock", "sector": "Healthcare", "sector_ar": "الرعاية الصحية",
        "industry": "Drug Manufacturers - General", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "doubtful",
        "description_ar": "شركة أبحاث دوائية حيوية متخصصة في المناعة والأعصاب (راجع نسبة الديون)."
    },
    {
        "symbol": "MRK", "name": "Merck & Co. Inc.", "name_ar": "ميرك",
        "asset_type": "Stock", "sector": "Healthcare", "sector_ar": "الرعاية الصحية",
        "industry": "Drug Manufacturers - General", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "شركة أدوية عالمية رائدة في الأبحاث الدوائية واللقاحات."
    },
    {
        "symbol": "TMO", "name": "Thermo Fisher Scientific", "name_ar": "ثيرمو فيشر",
        "asset_type": "Stock", "sector": "Healthcare", "sector_ar": "الرعاية الصحية",
        "industry": "Diagnostics & Research", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "مورّد عالمي للأجهزة المخبرية والتشخيص الطبي وعلوم الحياة."
    },
    {
        "symbol": "ISRG", "name": "Intuitive Surgical Inc.", "name_ar": "إنتويتيف سيرجيكال",
        "asset_type": "Stock", "sector": "Healthcare", "sector_ar": "الرعاية الصحية",
        "industry": "Medical Instruments & Supplies", "market": "NASDAQ", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "مطوّر الأنظمة الروبوتية الجراحية (Da Vinci) منخفضة التدخل."
    },
    {
        "symbol": "NVO", "name": "Novo Nordisk A/S", "name_ar": "نوفو نورديسك",
        "asset_type": "Stock", "sector": "Healthcare", "sector_ar": "الرعاية الصحية",
        "industry": "Biotechnology", "market": "NYSE", "country": "الدنمارك",
        "expected_status": "halal",
        "description_ar": "شركة دوائية أوروبية رائدة في علاجات السكري والأمراض المزمنة."
    },

    # ---------- Electric Vehicles, Consumer Goods & Retail ----------
    {
        "symbol": "TSLA", "name": "Tesla Inc.", "name_ar": "تسلا",
        "asset_type": "Stock", "sector": "Consumer Cyclical", "sector_ar": "السلع والتجزئة",
        "industry": "Auto Manufacturers", "market": "NASDAQ", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "رائدة السيارات الكهربائية وتخزين الطاقة النظيفة والألواح الشمسية."
    },
    {
        "symbol": "PG", "name": "Procter & Gamble Co.", "name_ar": "بروكتر آند جامبل",
        "asset_type": "Stock", "sector": "Consumer Defensive", "sector_ar": "السلع والتجزئة",
        "industry": "Household & Personal Products", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "شركة عالمية للمنتجات المنزلية والعناية الشخصية اليومية."
    },
    {
        "symbol": "KO", "name": "The Coca-Cola Company", "name_ar": "كوكاكولا",
        "asset_type": "Stock", "sector": "Consumer Defensive", "sector_ar": "السلع والتجزئة",
        "industry": "Beverages - Non-Alcoholic", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "doubtful",
        "description_ar": "شركة مشروبات عالمية غير كحولية (يُنصح بالتحقق من نسب الديون والسيولة)."
    },
    {
        "symbol": "PEP", "name": "PepsiCo Inc.", "name_ar": "بيبسيكو",
        "asset_type": "Stock", "sector": "Consumer Defensive", "sector_ar": "السلع والتجزئة",
        "industry": "Beverages - Non-Alcoholic", "market": "NASDAQ", "country": "الولايات المتحدة",
        "expected_status": "doubtful",
        "description_ar": "شركة أغذية ومشروبات عالمية (يُنصح بالتحقق من نسبة الديون)."
    },
    {
        "symbol": "WMT", "name": "Walmart Inc.", "name_ar": "وولمارت",
        "asset_type": "Stock", "sector": "Consumer Defensive", "sector_ar": "السلع والتجزئة",
        "industry": "Discount Stores", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "أكبر سلسلة متاجر تجزئة في العالم بملايين المنتجات اليومية."
    },
    {
        "symbol": "COST", "name": "Costco Wholesale Corp.", "name_ar": "كوستكو",
        "asset_type": "Stock", "sector": "Consumer Defensive", "sector_ar": "السلع والتجزئة",
        "industry": "Discount Stores", "market": "NASDAQ", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "سلسلة متاجر جملة بنظام العضوية ذات تدفقات نقدية مستقرة."
    },
    {
        "symbol": "HD", "name": "The Home Depot Inc.", "name_ar": "هوم ديبوت",
        "asset_type": "Stock", "sector": "Consumer Cyclical", "sector_ar": "السلع والتجزئة",
        "industry": "Home Improvement Retail", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "doubtful",
        "description_ar": "أكبر سلسلة متاجر لمواد البناء وتحسين المنازل (تُفحص نسبة الديون)."
    },
    {
        "symbol": "NKE", "name": "NIKE Inc.", "name_ar": "نايكي",
        "asset_type": "Stock", "sector": "Consumer Cyclical", "sector_ar": "السلع والتجزئة",
        "industry": "Footwear & Accessories", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "علامة تجارية عالمية للأحذية والملابس والمعدات الرياضية."
    },
    {
        "symbol": "AMZN", "name": "Amazon.com Inc.", "name_ar": "أمازون",
        "asset_type": "Stock", "sector": "Consumer Cyclical", "sector_ar": "السلع والتجزئة",
        "industry": "Internet Retail", "market": "NASDAQ", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "عملاق التجارة الإلكترونية والحوسبة السحابية (AWS)."
    },

    # ---------- Energy, Industrials & Logistics ----------
    {
        "symbol": "XOM", "name": "Exxon Mobil Corporation", "name_ar": "إكسون موبيل",
        "asset_type": "Stock", "sector": "Energy", "sector_ar": "الطاقة والصناعة",
        "industry": "Oil & Gas Integrated", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "إحدى كبرى شركات النفط والغاز والبتروكيماويات المتكاملة عالميًا."
    },
    {
        "symbol": "CVX", "name": "Chevron Corporation", "name_ar": "شيفرون",
        "asset_type": "Stock", "sector": "Energy", "sector_ar": "الطاقة والصناعة",
        "industry": "Oil & Gas Integrated", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "شركة طاقة عالمية تعمل في استكشاف وإنتاج وتكرير النفط والغاز."
    },
    {
        "symbol": "CAT", "name": "Caterpillar Inc.", "name_ar": "كاتربيلر",
        "asset_type": "Stock", "sector": "Industrials", "sector_ar": "الطاقة والصناعة",
        "industry": "Farm & Heavy Construction Machinery", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "doubtful",
        "description_ar": "أكبر مُصنّع عالمي لمعدات البناء الثقيلة والمحركات (راجع ذراع التمويل)."
    },
    {
        "symbol": "LIN", "name": "Linde plc", "name_ar": "ليندي",
        "asset_type": "Stock", "sector": "Basic Materials", "sector_ar": "الطاقة والصناعة",
        "industry": "Specialty Chemicals", "market": "NASDAQ", "country": "أيرلندا",
        "expected_status": "halal",
        "description_ar": "أكبر شركة غازات صناعية وهندسة في العالم."
    },
    {
        "symbol": "UPS", "name": "United Parcel Service", "name_ar": "يو بي إس",
        "asset_type": "Stock", "sector": "Industrials", "sector_ar": "الطاقة والصناعة",
        "industry": "Integrated Freight & Logistics", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "halal",
        "description_ar": "شركة شحن وخدمات لوجستية وسلاسل إمداد عالمية."
    },

    # ---------- Regional Arab Markets (Saudi Tadawul + Egyptian EGX) ----------
    {
        "symbol": "2222.SR", "name": "Saudi Arabian Oil Co. (Aramco)", "name_ar": "أرامكو السعودية",
        "asset_type": "Stock", "sector": "Energy", "sector_ar": "الطاقة والصناعة",
        "industry": "Oil & Gas Integrated", "market": "Tadawul", "country": "السعودية",
        "expected_status": "halal",
        "description_ar": "أكبر شركة طاقة وكيميائيات متكاملة في العالم وأكبر شركة مدرجة عربيًا."
    },
    {
        "symbol": "2010.SR", "name": "Saudi Basic Industries (SABIC)", "name_ar": "سابك",
        "asset_type": "Stock", "sector": "Basic Materials", "sector_ar": "الطاقة والصناعة",
        "industry": "Chemicals", "market": "Tadawul", "country": "السعودية",
        "expected_status": "halal",
        "description_ar": "شركة سعودية عالمية رائدة في البتروكيماويات والأسمدة والمعادن."
    },
    {
        "symbol": "7010.SR", "name": "Saudi Telecom Company (stc)", "name_ar": "إس تي سي (الاتصالات السعودية)",
        "asset_type": "Stock", "sector": "Communication Services", "sector_ar": "الاتصالات والإنترنت",
        "industry": "Telecom Services", "market": "Tadawul", "country": "السعودية",
        "expected_status": "halal",
        "description_ar": "المشغّل الأول لخدمات الاتصالات والبنية الرقمية في المملكة والمنطقة."
    },
    {
        "symbol": "2280.SR", "name": "Almarai Company", "name_ar": "المراعي",
        "asset_type": "Stock", "sector": "Consumer Defensive", "sector_ar": "السلع والتجزئة",
        "industry": "Packaged Foods", "market": "Tadawul", "country": "السعودية",
        "expected_status": "halal",
        "description_ar": "أكبر شركة متكاملة للألبان والأغذية والمشروبات في الشرق الأوسط."
    },
    {
        "symbol": "4013.SR", "name": "Dr. Sulaiman Al Habib Medical", "name_ar": "د. سليمان الحبيب الطبية",
        "asset_type": "Stock", "sector": "Healthcare", "sector_ar": "الرعاية الصحية",
        "industry": "Medical Care Facilities", "market": "Tadawul", "country": "السعودية",
        "expected_status": "halal",
        "description_ar": "مجموعة مستشفيات وخدمات رعاية صحية متقدمة في السعودية والخليج."
    },
    {
        "symbol": "ETEL.CA", "name": "Telecom Egypt", "name_ar": "المصرية للاتصالات (WE)",
        "asset_type": "Stock", "sector": "Communication Services", "sector_ar": "الاتصالات والإنترنت",
        "industry": "Telecom Services", "market": "EGX", "country": "مصر",
        "expected_status": "halal",
        "description_ar": "أول مشغل اتصالات متكامل في مصر ومزود خدمات الإنترنت والكابلات البحرية."
    },
    {
        "symbol": "TMGH.CA", "name": "Talaat Moustafa Group", "name_ar": "مجموعة طلعت مصطفى",
        "asset_type": "Stock", "sector": "Real Estate", "sector_ar": "العقارات والإنشاءات",
        "industry": "Real Estate - Development", "market": "EGX", "country": "مصر",
        "expected_status": "halal",
        "description_ar": "أكبر مطور عقاري في مصر للمجتمعات العمرانية المتكاملة (مدينتي، الرحاب)."
    },
    {
        "symbol": "SWDY.CA", "name": "Elsewedy Electric", "name_ar": "السويدي إليكتريك",
        "asset_type": "Stock", "sector": "Industrials", "sector_ar": "الطاقة والصناعة",
        "industry": "Electrical Equipment & Parts", "market": "EGX", "country": "مصر",
        "expected_status": "halal",
        "description_ar": "رائدة إقليميًا في الكابلات الكهربائية وحلول الطاقة والبنية التحتية."
    },
    {
        "symbol": "COMI.CA", "name": "Commercial International Bank", "name_ar": "البنك التجاري الدولي (CIB)",
        "asset_type": "Stock", "sector": "Financial Services", "sector_ar": "البنوك والتمويل التقليدي",
        "industry": "Banks - Regional", "market": "EGX", "country": "مصر",
        "expected_status": "haram",
        "description_ar": "بنك تجاري تقليدي في مصر (نشاط مصرفي ربوي غير متوافق مع معايير الفلترة)."
    },

    # ---------- Non-Compliant Companies (Educational Screening Examples) ----------
    {
        "symbol": "JPM", "name": "JPMorgan Chase & Co.", "name_ar": "جي بي مورجان تشيس",
        "asset_type": "Stock", "sector": "Financial Services", "sector_ar": "البنوك والتمويل التقليدي",
        "industry": "Banks - Diversified", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "haram",
        "description_ar": "أكبر بنك تجاري واستثماري تقليدي في الولايات المتحدة (نشاط بنكي ربوي)."
    },
    {
        "symbol": "BAC", "name": "Bank of America Corp.", "name_ar": "بنك أوف أمريكا",
        "asset_type": "Stock", "sector": "Financial Services", "sector_ar": "البنوك والتمويل التقليدي",
        "industry": "Banks - Diversified", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "haram",
        "description_ar": "مؤسسة مصرفية تقليدية تعتمد على الفوائد والإقراض الربوي."
    },
    {
        "symbol": "GS", "name": "The Goldman Sachs Group", "name_ar": "جولدمان ساكس",
        "asset_type": "Stock", "sector": "Financial Services", "sector_ar": "البنوك والتمويل التقليدي",
        "industry": "Capital Markets / Banking", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "haram",
        "description_ar": "بنك استثماري تقليدي وخدمات مالية قائمة على الفائدة."
    },
    {
        "symbol": "WFC", "name": "Wells Fargo & Company", "name_ar": "ويلز فارجو",
        "asset_type": "Stock", "sector": "Financial Services", "sector_ar": "البنوك والتمويل التقليدي",
        "industry": "Banks - Diversified", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "haram",
        "description_ar": "مجموعة مصرفية تقليدية وتمويل عقاري تقليدي (نشاط غير متوافق)."
    },
    {
        "symbol": "BRK-B", "name": "Berkshire Hathaway Inc.", "name_ar": "بيركشاير هاثاواي",
        "asset_type": "Stock", "sector": "Financial Services", "sector_ar": "البنوك والتمويل التقليدي",
        "industry": "Insurance - Diversified", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "haram",
        "description_ar": "شركة قابضة كبرى تعتمد بشكل أساسي على التأمين التقليدي والبنوك."
    },
    {
        "symbol": "BUD", "name": "Anheuser-Busch InBev", "name_ar": "آنهويزر بوش (مخمرات)",
        "asset_type": "Stock", "sector": "Consumer Defensive", "sector_ar": "أنشطة محظورة",
        "industry": "Beverages - Brewers", "market": "NYSE", "country": "بلجيكا",
        "expected_status": "haram",
        "description_ar": "أكبر شركة لتصنيع المشروبات الكحولية في العالم (نشاط محظور)."
    },
    {
        "symbol": "PM", "name": "Philip Morris International", "name_ar": "فيليب موريس",
        "asset_type": "Stock", "sector": "Consumer Defensive", "sector_ar": "أنشطة محظورة",
        "industry": "Tobacco", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "haram",
        "description_ar": "شركة عالمية لتصنيع التبغ والسجائر (نشاط محظور شرعيًا)."
    },
    {
        "symbol": "MO", "name": "Altria Group Inc.", "name_ar": "ألتريا للتبغ",
        "asset_type": "Stock", "sector": "Consumer Defensive", "sector_ar": "أنشطة محظورة",
        "industry": "Tobacco", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "haram",
        "description_ar": "شركة أمريكية متخصصة في منتجات التبغ (نشاط محظور)."
    },
    {
        "symbol": "LVS", "name": "Las Vegas Sands Corp.", "name_ar": "لاس فيجاس ساندز",
        "asset_type": "Stock", "sector": "Consumer Cyclical", "sector_ar": "أنشطة محظورة",
        "industry": "Resorts & Casinos", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "haram",
        "description_ar": "شركة كازينوهات ومنتجعات قمار عالمية (نشاط محظور)."
    },
    {
        "symbol": "LMT", "name": "Lockheed Martin Corp.", "name_ar": "لوكهيد مارتن",
        "asset_type": "Stock", "sector": "Industrials", "sector_ar": "أنشطة محظورة",
        "industry": "Aerospace & Defense", "market": "NYSE", "country": "الولايات المتحدة",
        "expected_status": "haram",
        "description_ar": "شركة صناعات عسكرية وأسلحة دفاعية (محظورة وفق معايير الفلترة)."
    },

    # ---------- Cryptocurrencies (Doubtful / Scholarly Debate) ----------
    {
        "symbol": "BTC-USD", "name": "Bitcoin USD", "name_ar": "بيتكوين",
        "asset_type": "Crypto", "sector": "Cryptocurrency", "sector_ar": "العملات الرقمية",
        "industry": "Digital Currency", "market": "Crypto", "country": "عالمي",
        "expected_status": "doubtful",
        "description_ar": "أكبر عملة رقمية مشفرة عالميًا؛ حكمها الشرعي محل خلاف بين العلماء."
    },
    {
        "symbol": "ETH-USD", "name": "Ethereum USD", "name_ar": "إيثيريوم",
        "asset_type": "Crypto", "sector": "Cryptocurrency", "sector_ar": "العملات الرقمية",
        "industry": "Smart Contracts Platform", "market": "Crypto", "country": "عالمي",
        "expected_status": "doubtful",
        "description_ar": "شبكة عقود ذكية وعملة رقمية؛ حكمها الشرعي محل خلاف ويُرجع فيه للجهات المعتمدة."
    },
    {
        "symbol": "SOL-USD", "name": "Solana USD", "name_ar": "سولانا",
        "asset_type": "Crypto", "sector": "Cryptocurrency", "sector_ar": "العملات الرقمية",
        "industry": "Blockchain Network", "market": "Crypto", "country": "عالمي",
        "expected_status": "doubtful",
        "description_ar": "عملة رقمية وشبكة بلوكشين عالية السرعة؛ تندرج ضمن الأصول المختلف في حكمها."
    },
]
