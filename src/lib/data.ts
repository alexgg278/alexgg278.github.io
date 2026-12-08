/** Public portfolio content adapted from the CV master in job-ai-search. Client names are limited to work experience. */
export type NavItem = { id: string; label: string };

export type Skill = {
  /** Stable id — also the key into TechLogo's BRAND / CONCEPT maps. */
  id: string;
  name: string;
  symbol: string;
};

export type SkillGroup = { family: string; short: string; skills: Skill[] };

export type Experience = {
  id: string;
  org: string;
  client?: string;
  mode?: string;
  title: string;
  start: string; // "YYYY-MM"
  end: string | null; // null = present
  period: string;
  status?: string;
  bullets: string[];
};

export type Education = {
  id: string;
  school: string;
  place: string;
  degree: string;
  start: string;
  end: string;
  period: string;
  bullets: string[];
};

export type Project = {
  id: string;
  index: string;
  title: string;
  /** Anonymised sector / client context for the public project card. */
  kicker: string;
  description: string;
  features: string[];
  /** Skill ids (see SKILL_GROUPS) — rendered as chips with tiny logos. */
  tech: string[];
  github: string | null;
};

export type CommunityItem = {
  id: string;
  name: string;
  /** Short context line, e.g. what I did there. */
  kicker: string;
  status: "Live" | "In progress" | "Volunteer";
  description: string;
  url: string;
  domain: string;
  /** Optional full-page capture stored in /public/community. */
  image: string;
  /** If set, the window shows these as an auto-advancing carousel instead of `image`. */
  slides?: string[];
};

export type Achievement = {
  id: string;
  /** Skill id for a real brand logo, or a CONCEPT icon id. */
  icon: string;
  value: number;
  decimals?: number;
  prefix?: string;
  suffix?: string;
  label: string;
  caption: string;
  detail: string;
};

export const PROFILE = {
  "name": "Alex González",
  "firstName": "Alex",
  "initials": "AG",
  "role": "Senior AI Engineer",
  "roles": [
    "Senior AI Engineer",
    "Forward Deployed Engineer (FDE)",
    "AI Architect",
    "Agentic AI",
    "Multi-Agent Systems",
    "RAG & Evaluation"
  ],
  "email": "alecgg27895@gmail.com",
  "phone": "+34 618 079 098",
  "phoneHref": "tel:+34618079098",
  "location": "Madrid, Spain",
  "website": "https://github.com/alexgg278",
  "websiteLabel": "github.com/alexgg278",
  "github": "https://github.com/alexgg278",
  "linkedin": "https://www.linkedin.com/in/alexgg278/",
  "resume": "/Alex-Gonzalez-CV.pdf",
  "booking": "",
  "portrait": "/profile/portrait.webp?v=9dcf60b765",
  "heroVideo": true,
  "resumeSummary": "AI Engineer and Architect designing and delivering production GenAI systems across banking, insurance and the public sector. I build multi-agent systems, RAG applications, MCP integrations and evaluation pipelines on AWS, Azure and Google Cloud, drawing on a background in data science and machine learning.",
  "aboutLine": "From the first client conversation to production: hands-on architecture, engineering and evaluation.",
  "current": {
    "title": "Senior AI Architect",
    "org": "Capgemini",
    "client": "Enterprise AI"
  },
  "card": {
    "id": "AG-2020",
    "dept": "Applied AI & Architecture",
    "validTill": "Since 2020"
  }
} as const;

export const NAV: NavItem[] = [
  {
    "id": "about",
    "label": "About"
  },
  {
    "id": "work",
    "label": "Work"
  },
  {
    "id": "experience",
    "label": "Journey"
  },
  {
    "id": "skills",
    "label": "Skills"
  },
  {
    "id": "certifications",
    "label": "Certifications"
  },
  {
    "id": "achievements",
    "label": "Impact"
  },
  {
    "id": "contact",
    "label": "Contact"
  }
];

export const SKILL_GROUPS: SkillGroup[] = [
  {
    "family": "GenAI & Agents",
    "short": "Agents",
    "skills": [
      {
        "id": "agents",
        "name": "Multi-agent systems",
        "symbol": "Ma"
      },
      {
        "id": "rag",
        "name": "Agentic RAG",
        "symbol": "Ra"
      },
      {
        "id": "mcp",
        "name": "Model Context Protocol",
        "symbol": "Mc"
      },
      {
        "id": "langgraph",
        "name": "LangGraph",
        "symbol": "Lg"
      },
      {
        "id": "langchain",
        "name": "LangChain",
        "symbol": "Lc"
      },
      {
        "id": "openai",
        "name": "OpenAI Agents SDK",
        "symbol": "Oa"
      },
      {
        "id": "apps-sdk",
        "name": "OpenAI Apps SDK",
        "symbol": "Ap"
      },
      {
        "id": "strands",
        "name": "Strands Agents",
        "symbol": "Sa"
      },
      {
        "id": "skills",
        "name": "Agent skills & tools",
        "symbol": "Sk"
      }
    ]
  },
  {
    "family": "Evals & Reliability",
    "short": "Evals",
    "skills": [
      {
        "id": "ragas",
        "name": "RAGAS",
        "symbol": "Rg"
      },
      {
        "id": "judge",
        "name": "LLM-as-a-judge",
        "symbol": "Lj"
      },
      {
        "id": "golden",
        "name": "Golden datasets",
        "symbol": "Gd"
      },
      {
        "id": "guardrails",
        "name": "Agent guardrails",
        "symbol": "Gr"
      },
      {
        "id": "langfuse",
        "name": "Langfuse",
        "symbol": "Lf"
      },
      {
        "id": "langsmith",
        "name": "LangSmith",
        "symbol": "Ls"
      }
    ]
  },
  {
    "family": "Cloud Platforms",
    "short": "Cloud",
    "skills": [
      {
        "id": "aws",
        "name": "AWS",
        "symbol": "Aw"
      },
      {
        "id": "bedrock",
        "name": "Amazon Bedrock",
        "symbol": "Br"
      },
      {
        "id": "sagemaker",
        "name": "SageMaker",
        "symbol": "Sm"
      },
      {
        "id": "athena",
        "name": "Athena",
        "symbol": "At"
      },
      {
        "id": "azure",
        "name": "Microsoft Azure",
        "symbol": "Az"
      },
      {
        "id": "ai-search",
        "name": "Azure AI Search",
        "symbol": "As"
      },
      {
        "id": "gcp",
        "name": "Google Cloud",
        "symbol": "Gc"
      },
      {
        "id": "bigquery",
        "name": "BigQuery",
        "symbol": "Bq"
      }
    ]
  },
  {
    "family": "Conversational AI",
    "short": "Voice",
    "skills": [
      {
        "id": "dialogflow",
        "name": "Dialogflow",
        "symbol": "Df"
      },
      {
        "id": "ces",
        "name": "Conversational Agents",
        "symbol": "Ca"
      },
      {
        "id": "rasa",
        "name": "Rasa",
        "symbol": "Rs"
      },
      {
        "id": "genesys",
        "name": "Genesys integration",
        "symbol": "Ge"
      },
      {
        "id": "voice",
        "name": "Voice agents",
        "symbol": "Vo"
      }
    ]
  },
  {
    "family": "ML & Data",
    "short": "ML / Data",
    "skills": [
      {
        "id": "python",
        "name": "Python",
        "symbol": "Py"
      },
      {
        "id": "sql",
        "name": "SQL",
        "symbol": "Sq"
      },
      {
        "id": "catboost",
        "name": "CatBoost",
        "symbol": "Cb"
      },
      {
        "id": "tensorflow",
        "name": "TensorFlow",
        "symbol": "Tf"
      },
      {
        "id": "pyspark",
        "name": "Spark",
        "symbol": "Sp"
      },
      {
        "id": "r",
        "name": "R",
        "symbol": "R"
      },
      {
        "id": "etl",
        "name": "ETL pipelines",
        "symbol": "Et"
      },
      {
        "id": "rl",
        "name": "Deep reinforcement learning",
        "symbol": "Rl"
      },
      {
        "id": "lstm",
        "name": "LSTM",
        "symbol": "Lt"
      }
    ]
  },
  {
    "family": "Engineering",
    "short": "Build",
    "skills": [
      {
        "id": "fastapi",
        "name": "FastAPI",
        "symbol": "Fa"
      },
      {
        "id": "docker",
        "name": "Docker",
        "symbol": "Dk"
      },
      {
        "id": "kubernetes",
        "name": "Kubernetes",
        "symbol": "K8"
      },
      {
        "id": "git",
        "name": "Git",
        "symbol": "Gt"
      },
      {
        "id": "postgresql",
        "name": "PostgreSQL",
        "symbol": "Pg"
      },
      {
        "id": "pydantic",
        "name": "Pydantic",
        "symbol": "Pd"
      },
      {
        "id": "cicd",
        "name": "CI/CD",
        "symbol": "Ci"
      },
      {
        "id": "semantic",
        "name": "Semantic layers",
        "symbol": "Sl"
      },
      {
        "id": "coding",
        "name": "AI coding agents",
        "symbol": "Ac"
      }
    ]
  }
];

export const EXPERIENCE: Experience[] = [
  {
    "id": "capgemini",
    "org": "Capgemini",
    "title": "Senior AI Architect",
    "start": "2025-04",
    "end": null,
    "period": "Apr 2025 – Present",
    "bullets": [
      "Co-led a four-developer team delivering BBVA’s ChatGPT app, designing its MCP server, RAG indexing and evaluation pipelines on AWS. Shipped to production in under two months.",
      "Co-lead a team of 7+ building customer digital twins for BBVA, covering 1 million customers in Italy and 300,000 in Germany with multi-agent systems and batch inference.",
      "Led delivery of document automation for BBVA: 20+ fields extracted per document, with 92% of documents fully error-free and manual review under a minute.",
      "Built a self-service analytics agent for BBVA business teams using a semantic repository, agent skills, FastAPI, Strands Agents and Athena.",
      "Designed a Google Cloud voice agent for Mapfre Mexico, integrated with Genesys and rolled out to 20% of national call volume.",
      "Delivered a production Rasa chatbot for DEHú, Spain’s electronic notification service."
    ],
    "mode": "Madrid, Spain · Hybrid"
  },
  {
    "id": "turing",
    "org": "Turing Challenge",
    "title": "Senior AI Engineer",
    "start": "2023-09",
    "end": "2025-03",
    "period": "Sep 2023 – Mar 2025",
    "bullets": [
      "Led a three-person team building a production multi-agent RFP response system for Ferrovial’s US team, reducing response time from four weeks to one.",
      "Implemented LangGraph verification loops, judge agents and agentic retrieval on an asynchronous Azure architecture.",
      "Built a production RAG assistant for a pharmaceutical services company with LangChain and Azure AI Search; evaluated answers with RAGAS, semantic similarity and LLM-as-a-judge."
    ],
    "mode": "Madrid, Spain · Remote"
  },
  {
    "id": "graphext",
    "org": "Graphext",
    "title": "Data Scientist",
    "start": "2021-04",
    "end": "2023-09",
    "period": "Apr 2021 – Sep 2023",
    "bullets": [
      "Built a CatBoost lead-scoring model from first-day BigQuery usage data to predict returning users and prioritise outreach.",
      "Shipped Apriori market basket analysis as a product feature and supported 10–20 customers with advanced analytics.",
      "Compared product ML models including UMAP, CatBoost and Transformers using Python, R and SQL."
    ],
    "mode": "Madrid, Spain"
  },
  {
    "id": "santander",
    "org": "Santander",
    "title": "Data Scientist",
    "start": "2020-09",
    "end": "2021-04",
    "period": "Sep 2020 – Apr 2021",
    "bullets": [
      "Managed risk department data in a Spark data lake using SQL as part of the Data Science Talent Program."
    ],
    "mode": "Madrid, Spain"
  },
  {
    "id": "ericsson",
    "org": "Ericsson",
    "title": "Cloud Engineer Intern",
    "start": "2020-01",
    "end": "2020-06",
    "period": "Jan 2020 – Jun 2020",
    "bullets": [
      "Completed a master’s thesis on deep reinforcement learning scheduling for distributed systems, implemented in TensorFlow and tested in a Python simulator.",
      "Built an LSTM model for cluster workload prediction and worked with Kubernetes."
    ],
    "mode": "Budapest, Hungary"
  }
];

export const EDUCATION: Education[] = [
  {
    "id": "msc",
    "school": "EIT Digital Master School",
    "place": "Madrid & Budapest",
    "degree": "MSc Data Science",
    "start": "2018",
    "end": "2020-07",
    "period": "2018 – Jul 2020",
    "bullets": [
      "First year at Universidad Politécnica de Madrid; second year at Eötvös Loránd University.",
      "Master’s thesis with Ericsson Cloud R&D on reinforcement learning for distributed scheduling."
    ]
  },
  {
    "id": "bsc",
    "school": "Universidad Politécnica de Madrid",
    "place": "Madrid, Spain",
    "degree": "BSc Telecommunications Engineering",
    "start": "2018-07",
    "end": "2018-07",
    "period": "Graduated Jul 2018",
    "bullets": [
      "Erasmus+ exchange at Tampere University of Technology, Finland, 2017–2018."
    ]
  }
];

export const PROJECTS: Project[] = [
  {
    "id": "chatgpt-app",
    "index": "01",
    "title": "Banking inside ChatGPT",
    "kicker": "One of Spain’s largest banks",
    "description": "An MCP-powered ChatGPT app that retrieves product information and renders interactive interfaces inside the conversation.",
    "features": [
      "Co-led a team of four developers",
      "Production delivery in under two months",
      "RAG indexing and evaluation pipelines",
      "Content updates trigger reindexing",
      "AWS Fargate, DynamoDB and CloudWatch"
    ],
    "tech": [
      "mcp",
      "apps-sdk",
      "openai",
      "rag",
      "aws"
    ],
    "github": null
  },
  {
    "id": "digital-twins",
    "index": "02",
    "title": "Customer Digital Twins",
    "kicker": "One of Spain’s largest banks",
    "description": "Multi-agent generation of customer profiles from sociodemographic, transaction, financial health, navigation and communication data.",
    "features": [
      "Co-leading a team of 7+",
      "Coverage: 1.3 million customers across two markets",
      "Data contracts and ETL into S3 and Athena",
      "Large-scale batch inference"
    ],
    "tech": [
      "agents",
      "bedrock",
      "sagemaker",
      "athena",
      "etl"
    ],
    "github": null
  },
  {
    "id": "analytics-agent",
    "index": "03",
    "title": "Ask Your Data",
    "kicker": "One of Spain’s largest banks",
    "description": "A self-service analytics agent that turns business questions into SQL, executes it on Athena and returns metrics and charts.",
    "features": [
      "Semantic repositories connect business terms to data",
      "Agent skills navigate the catalog",
      "Tools for SQL debugging and execution",
      "Used by a business payments team"
    ],
    "tech": [
      "strands",
      "fastapi",
      "athena",
      "semantic",
      "mcp"
    ],
    "github": null
  },
  {
    "id": "document-ai",
    "index": "04",
    "title": "Document Automation",
    "kicker": "One of Spain’s largest banks",
    "description": "Multimodal AI extracts structured information from varied PDF attachments and routes it for human review.",
    "features": [
      "20+ fields extracted per document",
      "92% of documents fully error-free",
      "Review time reduced to under a minute",
      "Golden datasets built with domain experts"
    ],
    "tech": [
      "gcp",
      "golden",
      "etl"
    ],
    "github": null
  },
  {
    "id": "voice-agent",
    "index": "05",
    "title": "Insurance Voice Agent",
    "kicker": "A large insurance company",
    "description": "A conversational agent for accident reports, claims and policy requests, integrated into an existing contact centre.",
    "features": [
      "Google Cloud conversational AI",
      "Genesys integration",
      "Rolled out to 20% of national call volume",
      "Over 90% of calls correctly routed during rollout"
    ],
    "tech": [
      "dialogflow",
      "ces",
      "genesys",
      "voice",
      "gcp"
    ],
    "github": null
  },
  {
    "id": "rfp-agents",
    "index": "06",
    "title": "Multi-Agent Proposal Writing",
    "kicker": "A major infrastructure and construction company",
    "description": "A production system that drafts RFP responses using agentic retrieval, verification loops and judge agents.",
    "features": [
      "Led a three-person team",
      "Response time reduced from four weeks to one",
      "Validated against 20 real RFPs",
      "Asynchronous serverless Azure architecture"
    ],
    "tech": [
      "langgraph",
      "agents",
      "rag",
      "judge",
      "azure"
    ],
    "github": null
  },
  {
    "id": "compliance-rag",
    "index": "07",
    "title": "Compliance-Aware RAG",
    "kicker": "A pharmaceutical services company",
    "description": "A production assistant grounded in sales guides, using hybrid retrieval and semantic ranking.",
    "features": [
      "LangChain and Azure AI Search",
      "RAGAS evaluation pipelines",
      "Faithfulness, relevancy and context recall",
      "Semantic similarity and LLM-as-a-judge"
    ],
    "tech": [
      "langchain",
      "ai-search",
      "ragas",
      "judge",
      "azure"
    ],
    "github": null
  }
];

export const COMMUNITY: CommunityItem[] = [];

export const CERTIFICATIONS: { title: string; issuer: string; href?: string }[] = [
  {
    "title": "Claude Certified Developer – Foundations",
    "issuer": "Anthropic · Aug 2026"
  },
  {
    "title": "AWS Certified Machine Learning Engineer – Associate",
    "issuer": "Amazon Web Services · Apr 2026"
  },
  {
    "title": "AWS Certified Solutions Architect – Associate",
    "issuer": "Amazon Web Services · Jan 2026"
  },
  {
    "title": "Microsoft Certified: Azure AI Engineer Associate (AI-102)",
    "issuer": "Microsoft · 2023"
  }
];

export const ACHIEVEMENTS: Achievement[] = [
  {
    "id": "profiles",
    "icon": "llm",
    "value": 1.3,
    "decimals": 1,
    "suffix": "M",
    "label": "Customer profiles",
    "caption": "Customer digital twins",
    "detail": "Coverage across two European banking markets."
  },
  {
    "id": "documents",
    "icon": "doc",
    "value": 92,
    "suffix": "%",
    "label": "Error-free documents",
    "caption": "Document automation",
    "detail": "20+ fields extracted per document, with review under a minute."
  },
  {
    "id": "rfp",
    "icon": "agile",
    "value": 75,
    "suffix": "%",
    "prefix": "−",
    "label": "Proposal turnaround time",
    "caption": "Multi-agent proposal writing",
    "detail": "From four weeks to one, with business-validated drafts."
  },
  {
    "id": "team",
    "icon": "llm",
    "value": 7,
    "suffix": "+",
    "label": "Developers co-led",
    "caption": "Customer digital twins",
    "detail": "Hands-on architecture and delivery with a multidisciplinary team."
  }
];
export const ALL_SKILLS = SKILL_GROUPS.flatMap((g) =>
  g.skills.map((s) => ({ ...s, family: g.family, short: g.short })),
);

export function skillById(id: string) {
  return ALL_SKILLS.find((s) => s.id === id);
}

export function projectsUsing(skillId: string) {
  return PROJECTS.filter((p) => p.tech.includes(skillId));
}

/** Section index used by the "03 — Selected work" tags, in page order (empty sections are skipped). */
export const SECTION_INDEX: Record<string, string> = Object.fromEntries(
  [
    "about",
    ...(PROJECTS.length ? ["work"] : []),
    "experience",
    "skills",
    ...(CERTIFICATIONS.length ? ["certifications"] : []),
    ...(COMMUNITY.length ? ["community"] : []),
    ...(ACHIEVEMENTS.length ? ["achievements"] : []),
    "contact",
  ].map((id, i) => [id, String(i + 1).padStart(2, "0")]),
);
