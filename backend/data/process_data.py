"""Structured representation of the General Energy Product Management Processor."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass(frozen=True)
class Disposition:
    name: str
    definition: str


@dataclass(frozen=True)
class GovernanceModel:
    description: str
    voting_rule: str
    dispositions: List[Disposition]


@dataclass(frozen=True)
class DeliverableGroup:
    title: str
    items: List[str]


@dataclass(frozen=True)
class Gate:
    id: str
    name: str
    focus: str
    evaluation: str
    deliverable_groups: List[DeliverableGroup]


@dataclass(frozen=True)
class HLPRDSection:
    section: str
    description: str
    focus_examples: str


@dataclass(frozen=True)
class AssessmentArea:
    name: str
    deliverable_source: str
    key_activities: List[str]


@dataclass(frozen=True)
class BestPractice:
    theme: str
    practices: List[str]


@dataclass(frozen=True)
class RACIEntry:
    activity_gate: str
    product_manager: str
    engineering_lead: str
    quality_manager: str
    supply_chain: str
    regulatory: str
    marketing: str
    executive_sponsor: str


@dataclass(frozen=True)
class AppendixItem:
    name: str
    description: str


@dataclass(frozen=True)
class DocumentControl:
    version: str
    effective_date: Optional[str]
    review_cycle: str
    owner: str


@dataclass(frozen=True)
class ProductManagementProcess:
    title: str
    description: str
    governance: GovernanceModel
    gates: List[Gate]
    hlprd_sections: List[HLPRDSection]
    assessment_framework: List[AssessmentArea]
    best_practices: List[BestPractice]
    raci_matrix: List[RACIEntry]
    appendix: List[AppendixItem]
    document_control: DocumentControl
    applicability_note: str


PROCESS_DEFINITION = ProductManagementProcess(
    title="General Energy Product Management Processor",
    description=(
        "A gated development model combining Stage Gates for commercial and budget "
        "decisions with Technical Reviews for design validation and readiness."
    ),
    governance=GovernanceModel(
        description=(
            "Gate decisions are made by a voting body of key stakeholders (Approvers) "
            "who review deliverables and disposition the project at each milestone."
        ),
        voting_rule=(
            "Super majority (two thirds) required for approval. Simple majority or ties "
            "escalate to the CEO or Executive Sponsor. Abstentions are excluded."
        ),
        dispositions=[
            Disposition(
                name="Approved",
                definition=(
                    "Project is fully greenlighted with confirmed commitment. "
                    "Next gate timeline, deliverables, and resources are agreed."
                ),
            ),
            Disposition(
                name="Conditional Pass",
                definition=(
                    "Project advances subject to completion of specified conditions by a "
                    "defined deadline. Requires closing action requests or milestones."
                ),
            ),
            Disposition(
                name="Kill (Terminate)",
                definition=(
                    "Project exhibits poor strategic fit, unacceptable ROI, or "
                    "insurmountable barriers. Work stops and resources are reassigned."
                ),
            ),
            Disposition(
                name="Hold (Defer)",
                definition=(
                    "Project retains strategic merit but timing, market, or resourcing "
                    "is unfavorable. Reconsider when circumstances improve."
                ),
            ),
            Disposition(
                name="Recycle (Revise)",
                definition=(
                    "Core concept is viable yet deliverables need substantial "
                    "improvement. Team addresses gaps and resubmits."
                ),
            ),
        ],
    ),
    gates=[
        Gate(
            id="Gate 1",
            name="Gate 1 — Commercial & Budget Approval",
            focus="Market opportunity validation and financial commitment.",
            evaluation="Initial market assessment and business case validation.",
            deliverable_groups=[
                DeliverableGroup(
                    title="Opportunity Alignment",
                    items=[
                        "Document customer problems, target segments, and success milestones inside the HLPRD.",
                        "Validate assumptions through early customer, partner, or field feedback sessions.",
                        "Capture the top commercial and technical risks with mitigation owners and timing.",
                    ],
                ),
                DeliverableGroup(
                    title="Financial & Resource Reflection",
                    items=[
                        "Build a budget scenario covering certification, risk-buy, and contingency reserves.",
                        "Confirm resource commitments (internal and supplier) through the next gate milestones.",
                        "Identify trigger milestones that unlock additional funding, hires, or partnerships.",
                    ],
                ),
                DeliverableGroup(
                    title="Program Planning & Dependencies",
                    items=[
                        "Map the integrated schedule with discovery, design, and regulatory checkpoints.",
                        "Assess critical dependencies (supply, compliance, digital) alongside fallback plans.",
                        "Outline a preliminary pilot/beta plan including entry/exit criteria and decision points.",
                    ],
                ),
                DeliverableGroup(
                    title="Gate Review Preparation",
                    items=[
                        "Assemble decision materials summarizing business case, milestone path, and risk profile.",
                        "Clarify the go/no-go recommendation with trade-offs for approvers before the meeting.",
                    ],
                ),
            ],
        ),
        Gate(
            id="Gate 2",
            name="Gate 2 — Design Lock",
            focus="Finalize technical specifications and validate prototypes.",
            evaluation="Design freeze supported by prototype validation activities.",
            deliverable_groups=[
                DeliverableGroup(
                    title="Design Integrity",
                    items=[
                        "Freeze hardware, firmware, and mechanical baselines with cross-functional sign-off.",
                        "Review design risks (DFM, safety, cybersecurity) and log mitigation owners and timing.",
                    ],
                ),
                DeliverableGroup(
                    title="Prototype & Approval Readiness",
                    items=[
                        "Confirm prototypes meet functional and reliability targets required for design lock.",
                        "Define certification and regulatory approval pathways with milestone checkpoints.",
                        "Feed prototype learnings into the backlog and risk register with clear actions.",
                    ],
                ),
                DeliverableGroup(
                    title="Verification & Test Planning",
                    items=[
                        "Approve the system test plan (SAT, regression, cybersecurity) with success metrics.",
                        "Schedule labs, equipment, and talent for upcoming verification milestones.",
                    ],
                ),
                DeliverableGroup(
                    title="Commercial & Supply Readiness",
                    items=[
                        "Cost the BOM with supplier commitments and address lead-time or single-source risks.",
                        "Review packaging, service strategy, and warranty assumptions with business owners.",
                        "Document Gate 3 entry criteria and handoffs for operations, quality, and support teams.",
                    ],
                ),
            ],
        ),
        Gate(
            id="Gate 3",
            name="Gate 3 — Product Ready",
            focus="Validate production readiness and market preparedness.",
            evaluation="Verification testing complete and commercial infrastructure ready.",
            deliverable_groups=[
                DeliverableGroup(
                    title="Validation & Reliability",
                    items=[
                        "Verify SAT and beta trials meet performance targets under real-world conditions.",
                        "Complete reliability stresses (thermal, vibration, lifecycle) and close open risks.",
                        "Prepare the product approval package capturing hardware, firmware, and software sign-off.",
                    ],
                ),
                DeliverableGroup(
                    title="Documentation & Training",
                    items=[
                        "Validate installation, commissioning, and service manuals with pilot feedback.",
                        "Ensure sales, support, and operations teams have rehearsed the training materials.",
                        "Align documentation version control with change management procedures.",
                    ],
                ),
                DeliverableGroup(
                    title="Commercial Infrastructure",
                    items=[
                        "Finalize warranty definition with cost models and support workflows.",
                        "Confirm supply chain, logistics, and spare parts readiness for scale.",
                        "Rehearse customer support tools and escalation paths ahead of launch.",
                    ],
                ),
                DeliverableGroup(
                    title="Launch Decision Readiness",
                    items=[
                        "Stress-test pricing, messaging, and launch KPIs with the go-to-market team.",
                        "Review outstanding risks with owners and confirm launch gate criteria.",
                        "Approve the transition plan into manufacturing operations and sustaining teams.",
                    ],
                ),
            ],
        ),
        Gate(
            id="Gate 4",
            name="Gate 4 — Product Launch",
            focus="Authorize go-to-market execution across launch geographies.",
            evaluation="Executive review confirms readiness for commercial launch.",
            deliverable_groups=[
                DeliverableGroup(
                    title="Manufacturing & Quality Execution",
                    items=[
                        "Validate production line readiness and first-article yield against targets.",
                        "Activate quality control plans, audits, and change management processes.",
                        "Confirm total product cost remains within approved budget assumptions.",
                    ],
                ),
                DeliverableGroup(
                    title="Aftersales & Warranty Operations",
                    items=[
                        "Ensure RMA, service, and spare-part processes are live with metrics in place.",
                        "Confirm remote monitoring and software update capabilities with incident response defined.",
                        "Rehearse warranty claim workflows and customer communications for escalations.",
                    ],
                ),
                DeliverableGroup(
                    title="Market Launch & Logistics",
                    items=[
                        "Secure distribution, logistics, and recycling/compliance readiness for each market.",
                        "Complete channel enablement including sales training and launch collateral.",
                        "Model inventory ramp and replenishment triggers with risk scenarios documented.",
                    ],
                ),
                DeliverableGroup(
                    title="Post-Launch Governance",
                    items=[
                        "Establish a 30/60/90 day review cadence with KPIs and accountable owners.",
                        "Capture lessons learned and feed insights into the roadmap and backlog.",
                        "Record the executive go/no-go decision and launch scope for each geography.",
                    ],
                ),
            ],
        ),
    ],
    hlprd_sections=[
        HLPRDSection(
            section="Problem Description",
            description=(
                "Identify market needs, customer pain points, and gaps in current solutions."
            ),
            focus_examples=(
                "Example: Customers lack remote monitoring capabilities; existing options "
                "are fragmented, expensive, or require multiple platforms."
            ),
        ),
        HLPRDSection(
            section="Feature Request",
            description="Detail functional specifications addressing the problem.",
            focus_examples=(
                "Example: Fleet dashboard for monitoring, predictive maintenance, analytics, "
                "plus mobile app integration for remote control."
            ),
        ),
        HLPRDSection(
            section="Motivation",
            description="Explain strategic rationale, business impact, and positioning.",
            focus_examples=(
                "Example: Expand TAM into commercial/industrial segments, improve retention, "
                "and raise ASP by 15–20% via value-added software."
            ),
        ),
        HLPRDSection(
            section="Solution Options & Concept",
            description=(
                "Outline high-level architectural approaches with evaluation criteria."
            ),
            focus_examples=(
                "Option A: Cloud-native with MQTT. Option B: Edge computing. Evaluate "
                "scalability, latency, cost, cybersecurity."
            ),
        ),
        HLPRDSection(
            section="Main Workflow",
            description="Capture development sequence and dependencies.",
            focus_examples=(
                "PRD → Concept → Architecture → Prototyping → Pilot Deployment → Verification."
            ),
        ),
        HLPRDSection(
            section="Solution Verification",
            description=(
                "Define validation methods ensuring solution meets requirements before launch."
            ),
            focus_examples=(
                "Staging tests: API performance, load (1000+ users). Beta: 20 installs across "
                "segments. Criteria: 95% uptime, <2s response, zero critical vulnerabilities."
            ),
        ),
        HLPRDSection(
            section="Success Metrics",
            description="Set quantifiable goals to measure post-launch effectiveness.",
            focus_examples=(
                "Goals: 40% adoption within 12 months; reduce service calls by 30%; "
                "achieve NPS > 50."
            ),
        ),
    ],
    assessment_framework=[
        AssessmentArea(
            name="Hardware & Firmware",
            deliverable_source="Gate 2, Gate 3, Gate 4",
            key_activities=[
                "Prototype validation, connector reliability, TC200 thermal cycling.",
                "Functionality, voltage, visual inspections, EMC testing, safety certifications.",
            ],
        ),
        AssessmentArea(
            name="Digital & Software",
            deliverable_source="System control docs, Gate 3, Gate 4",
            key_activities=[
                "Functional, integration, regression testing with internal beta groups.",
                "Staging/beta verification for APIs, data accuracy, UI/UX, cybersecurity.",
                "Mobile app validation across iOS/Android.",
            ],
        ),
        AssessmentArea(
            name="Site Acceptance",
            deliverable_source="Gate 2, Gate 3",
            key_activities=[
                "SAT at representative customer sites (residential, commercial, industrial).",
                "Real-world performance validation and interoperability checks.",
            ],
        ),
        AssessmentArea(
            name="Certification & Compliance",
            deliverable_source="Gate 2, Gate 3, Gate 4",
            key_activities=[
                "Plan → Update → Final certification lifecycle management.",
                "Safety standards (UL, CE, IEC), grid interconnection, cybersecurity.",
                "Battery compliance (UN38.3, UL9540A).",
            ],
        ),
        AssessmentArea(
            name="Field Reliability & Durability",
            deliverable_source="Gate 3, Gate 4",
            key_activities=[
                "Environmental testing (humidity, salt spray, dust ingress).",
                "Mechanical stress (vibration, shock) and accelerated life testing.",
                "Field failure mode analysis from pilot deployments.",
            ],
        ),
    ],
    best_practices=[
        BestPractice(
            theme="Cross-Functional Collaboration",
            practices=[
                "Use Integrated Product Teams from Gate 1 for alignment.",
                "Engage critical suppliers early to optimize cost and manufacturability.",
            ],
        ),
        BestPractice(
            theme="Risk Management",
            practices=[
                "Update risk register every gate with mitigations and owners.",
                "Develop contingency plans for high-impact risks.",
            ],
        ),
        BestPractice(
            theme="Customer-Centric Validation",
            practices=[
                "Gather Voice of Customer before Gate 1 and after Gate 3 beta.",
                "Run pilot programs across diverse segments.",
            ],
        ),
        BestPractice(
            theme="Agile Integration",
            practices=[
                "Use sprint-based development for software/firmware between gates.",
                "Establish fast feedback loops during Gate 2–Gate 3 phases.",
            ],
        ),
        BestPractice(
            theme="Documentation Excellence",
            practices=[
                "Maintain living documents in collaborative platforms.",
                "Apply rigorous change management with traceability.",
            ],
        ),
        BestPractice(
            theme="Post-Launch Excellence",
            practices=[
                "Conduct 30/60/90-day launch reviews to measure success metrics.",
                "Feed field data into future roadmaps for continuous improvement.",
            ],
        ),
    ],
    raci_matrix=[
        RACIEntry(
            activity_gate="Gate 1 Commercial Approval",
            product_manager="A/R",
            engineering_lead="C",
            quality_manager="C",
            supply_chain="C",
            regulatory="C",
            marketing="C",
            executive_sponsor="A",
        ),
        RACIEntry(
            activity_gate="Gate 2 Design Lock",
            product_manager="R",
            engineering_lead="A",
            quality_manager="C",
            supply_chain="C",
            regulatory="I",
            marketing="I",
            executive_sponsor="I",
        ),
        RACIEntry(
            activity_gate="Gate 3 Product Ready",
            product_manager="R",
            engineering_lead="A",
            quality_manager="A",
            supply_chain="C",
            regulatory="A",
            marketing="C",
            executive_sponsor="I",
        ),
        RACIEntry(
            activity_gate="Gate 4 Launch",
            product_manager="A/R",
            engineering_lead="C",
            quality_manager="C",
            supply_chain="A",
            regulatory="A",
            marketing="A",
            executive_sponsor="A",
        ),
    ],
    appendix=[
        AppendixItem(
            name="HLPRD Template",
            description="Standard format covering problem definition through success metrics.",
        ),
        AppendixItem(
            name="Gate Review Checklist",
            description="Comprehensive readiness assessment for each gate.",
        ),
        AppendixItem(
            name="Risk Register Template",
            description="Tracks risks, likelihood, impact, and mitigation.",
        ),
        AppendixItem(
            name="Test Plan Templates",
            description="Hardware, software, SAT, and certification protocols.",
        ),
        AppendixItem(
            name="Go/No-Go Decision Framework",
            description="Scoring rubric to drive gate approvals.",
        ),
    ],
    document_control=DocumentControl(
        version="1.0",
        effective_date=None,
        review_cycle="Annual or upon significant process changes",
        owner="Product Management Office",
    ),
    applicability_note=(
        "Adaptable across energy product categories including solar inverters, battery "
        "energy storage systems, EV chargers, microgrids, and energy management systems. "
        "Tailor gate criteria and deliverables to product complexity and market needs."
    ),
)
