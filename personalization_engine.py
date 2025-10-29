#!/usr/bin/env python3
"""
Personalization Engine for Email Crafting

Uses extracted business intelligence to create highly personalized emails
with dynamic content based on:
- Industry
- Keywords
- Company size indicators
- Mission/vision alignment
- Geographic location
"""

from typing import Dict, List, Optional
import random
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PersonalizationEngine:
    """Generate personalized email content based on business intelligence"""
    
    # Industry-specific value propositions
    INDUSTRY_VALUE_PROPS = {
        'technology': [
            "accelerate your digital transformation",
            "scale your tech infrastructure efficiently",
            "enhance your software development lifecycle",
            "modernize your technology stack"
        ],
        'finance': [
            "streamline your financial operations",
            "enhance security and compliance",
            "improve customer financial experiences",
            "optimize your fintech capabilities"
        ],
        'healthcare': [
            "improve patient care delivery",
            "enhance healthcare management systems",
            "ensure regulatory compliance",
            "modernize health information systems"
        ],
        'education': [
            "enhance learning experiences",
            "modernize educational infrastructure",
            "improve student engagement",
            "streamline educational administration"
        ],
        'hospitality': [
            "enhance guest experiences",
            "optimize hospitality operations",
            "increase booking conversions",
            "improve customer satisfaction"
        ],
        'retail': [
            "boost online and offline sales",
            "enhance customer shopping experiences",
            "optimize inventory management",
            "increase customer retention"
        ],
        'default': [
            "optimize your business operations",
            "accelerate your growth trajectory",
            "enhance operational efficiency",
            "drive business transformation"
        ]
    }
    
    # Pain point templates by industry
    PAIN_POINTS = {
        'technology': [
            "keeping up with rapid technological changes",
            "scaling infrastructure cost-effectively",
            "maintaining competitive advantage in innovation"
        ],
        'finance': [
            "meeting evolving regulatory requirements",
            "preventing fraud and security breaches",
            "delivering seamless digital experiences"
        ],
        'healthcare': [
            "managing patient data securely",
            "improving operational efficiency",
            "ensuring regulatory compliance"
        ],
        'education': [
            "engaging students in digital learning",
            "managing administrative complexity",
            "adapting to modern educational needs"
        ],
        'hospitality': [
            "maximizing occupancy rates",
            "delivering exceptional guest experiences",
            "managing operations efficiently"
        ],
        'retail': [
            "competing with e-commerce giants",
            "managing omnichannel operations",
            "understanding customer behavior"
        ],
        'default': [
            "staying competitive in your market",
            "managing operational complexity",
            "driving sustainable growth"
        ]
    }
    
    # Opening lines based on company info
    OPENING_TEMPLATES = [
        "I came across {company_name} and was impressed by {impressive_thing}.",
        "As a {industry} leader in {location}, {company_name} caught my attention.",
        "I noticed {company_name}'s focus on {focus_area} and wanted to reach out.",
        "Your work in {focus_area} at {company_name} is impressive.",
        "{company_name}'s commitment to {value} resonates with our mission."
    ]
    
    def __init__(self):
        """Initialize the personalization engine"""
        logger.info("Personalization Engine initialized")
    
    def generate_personalized_email(
        self,
        analysis: Dict,
        sender_name: str = "John Doe",
        sender_company: str = "TechSolutions Inc",
        product_name: str = "our platform"
    ) -> Dict[str, str]:
        """
        Generate a personalized email based on business intelligence
        
        Args:
            analysis: Output from EntityKeywordExtractor.analyze_business()
            sender_name: Name of the sender
            sender_company: Company of the sender
            product_name: Product/service being offered
            
        Returns:
            Dict with 'subject', 'body', and 'personalization_factors'
        """
        logger.info(f"\n{'='*80}")
        logger.info("✍️  Generating personalized email...")
        logger.info(f"{'='*80}\n")
        
        # Extract key info
        entities = analysis.get('entities', {})
        keywords = analysis.get('keywords', [])
        industries = analysis.get('industries', [])
        mission = analysis.get('mission')
        
        # Determine company name
        company_name = self._extract_company_name(entities)
        
        # Determine primary industry
        primary_industry = industries[0] if industries else 'default'
        
        # Determine location
        location = entities.get('locations', [''])[0] if entities.get('locations') else 'your region'
        
        # Determine focus area from keywords
        focus_area = keywords[0][0] if keywords else 'innovation'
        
        # Build personalization factors
        personalization_factors = {
            'company_name': company_name,
            'industry': primary_industry,
            'location': location,
            'focus_area': focus_area,
            'has_mission': mission is not None,
            'keywords': [kw[0] for kw in keywords[:5]],
            'entities_found': sum(len(v) for v in entities.values())
        }
        
        # Generate subject line
        subject = self._generate_subject(personalization_factors)
        
        # Generate email body
        body = self._generate_body(
            personalization_factors,
            analysis,
            sender_name,
            sender_company,
            product_name
        )
        
        logger.info("✅ Email generated successfully!")
        logger.info(f"   Personalization score: {self._calculate_personalization_score(personalization_factors)}/10")
        
        return {
            'subject': subject,
            'body': body,
            'personalization_factors': personalization_factors
        }
    
    def _extract_company_name(self, entities: Dict) -> str:
        """Extract the most likely company name from entities"""
        orgs = entities.get('organizations', [])
        if orgs:
            # Return the first organization mentioned (likely the company itself)
            return orgs[0]
        return "your organization"
    
    def _generate_subject(self, factors: Dict) -> str:
        """Generate personalized subject line"""
        
        templates = [
            f"Quick question about {factors['company_name']}'s {factors['focus_area']}",
            f"Helping {factors['industry']} companies in {factors['location']}",
            f"{factors['company_name']} + innovation in {factors['focus_area']}?",
            f"Thoughts on {factors['focus_area']} for {factors['company_name']}",
            f"Noticed your work in {factors['focus_area']}"
        ]
        
        return random.choice(templates)
    
    def _generate_body(
        self,
        factors: Dict,
        analysis: Dict,
        sender_name: str,
        sender_company: str,
        product_name: str
    ) -> str:
        """Generate personalized email body"""
        
        company_name = factors['company_name']
        industry = factors['industry']
        location = factors['location']
        focus_area = factors['focus_area']
        mission = analysis.get('mission', '')
        
        # Opening paragraph - personalized
        opening = self._generate_opening(factors, mission)
        
        # Value proposition - industry specific
        value_props = self.INDUSTRY_VALUE_PROPS.get(industry, self.INDUSTRY_VALUE_PROPS['default'])
        value_prop = random.choice(value_props)
        
        # Pain point - industry specific
        pain_points = self.PAIN_POINTS.get(industry, self.PAIN_POINTS['default'])
        pain_point = random.choice(pain_points)
        
        # Compose email
        email_body = f"""Hi there,

{opening}

Many {industry} companies we work with face challenges around {pain_point}. We've helped organizations similar to {company_name} {value_prop} through {product_name}.

{self._generate_social_proof(industry, location)}

Would you be open to a brief conversation about how we might help {company_name} with {focus_area}? I'd love to learn more about your current priorities.

Best regards,
{sender_name}
{sender_company}

P.S. {self._generate_ps(factors)}"""
        
        return email_body
    
    def _generate_opening(self, factors: Dict, mission: Optional[str]) -> str:
        """Generate personalized opening paragraph"""
        
        company_name = factors['company_name']
        location = factors['location']
        industry = factors['industry']
        focus_area = factors['focus_area']
        
        # If we have mission statement, reference it
        if mission:
            impressive_thing = "your clear mission and focus"
        else:
            impressive_thing = f"your work in {focus_area}"
        
        # Select template and fill it
        template = random.choice([
            f"I came across {company_name} and was impressed by {impressive_thing}.",
            f"As a {industry} leader in {location}, {company_name} caught my attention.",
            f"I noticed {company_name}'s focus on {focus_area} and wanted to reach out."
        ])
        
        return template
    
    def _generate_social_proof(self, industry: str, location: str) -> str:
        """Generate relevant social proof"""
        
        social_proof_templates = [
            f"We've helped over 50 {industry} companies achieve an average 40% improvement in operational efficiency.",
            f"Companies in {location} we've worked with have seen significant ROI within 6 months.",
            f"Our {industry} clients have consistently rated us 4.8/5 for solution effectiveness.",
            f"We recently helped a {industry} company in {location} achieve remarkable results."
        ]
        
        return random.choice(social_proof_templates)
    
    def _generate_ps(self, factors: Dict) -> str:
        """Generate personalized P.S."""
        
        focus_area = factors['focus_area']
        company_name = factors['company_name']
        
        ps_templates = [
            f"I'd be happy to share some insights on {focus_area} trends we're seeing.",
            f"I have a case study on {focus_area} that might interest {company_name}.",
            f"Would love to hear {company_name}'s perspective on {focus_area}.",
            f"I'm working on research about {focus_area} and would value your input."
        ]
        
        return random.choice(ps_templates)
    
    def _calculate_personalization_score(self, factors: Dict) -> int:
        """Calculate personalization score (1-10)"""
        
        score = 5  # Base score
        
        # Add points for personalization factors
        if factors['company_name'] != "your organization":
            score += 2
        if factors['industry'] != 'default':
            score += 1
        if factors['location'] != 'your region':
            score += 1
        if factors['has_mission']:
            score += 1
        if factors['entities_found'] > 5:
            score += 1
        
        return min(score, 10)
    
    def generate_personalization_rules(self) -> Dict:
        """
        Return the personalization rules as a structured format
        
        Returns:
            Dict describing all personalization rules
        """
        rules = {
            "overview": "Email personalization based on business intelligence extraction",
            "rules": [
                {
                    "rule_id": 1,
                    "name": "Company Name Personalization",
                    "description": "Extract and use actual company name from entities",
                    "impact": "High",
                    "implementation": "Use first organization entity found, fallback to 'your organization'"
                },
                {
                    "rule_id": 2,
                    "name": "Industry-Specific Value Proposition",
                    "description": "Tailor value props based on detected industry",
                    "impact": "High",
                    "implementation": "Map industries to relevant value propositions",
                    "industries_supported": list(self.INDUSTRY_VALUE_PROPS.keys())
                },
                {
                    "rule_id": 3,
                    "name": "Industry-Specific Pain Points",
                    "description": "Reference relevant pain points for each industry",
                    "impact": "Medium",
                    "implementation": "Use industry-mapped pain point templates"
                },
                {
                    "rule_id": 4,
                    "name": "Location-Based Personalization",
                    "description": "Reference geographic location when available",
                    "impact": "Medium",
                    "implementation": "Extract from location entities, use in context"
                },
                {
                    "rule_id": 5,
                    "name": "Focus Area Integration",
                    "description": "Use top keywords to identify focus areas",
                    "impact": "High",
                    "implementation": "Use highest-scoring keyword as focus area"
                },
                {
                    "rule_id": 6,
                    "name": "Mission/Vision Awareness",
                    "description": "Reference mission when detected",
                    "impact": "High",
                    "implementation": "Mention 'clear mission' when mission statement found"
                },
                {
                    "rule_id": 7,
                    "name": "Social Proof Relevance",
                    "description": "Provide industry/location-specific social proof",
                    "impact": "Medium",
                    "implementation": "Generate social proof mentioning industry or location"
                },
                {
                    "rule_id": 8,
                    "name": "Dynamic Subject Lines",
                    "description": "Generate subject lines using company name and focus area",
                    "impact": "High",
                    "implementation": "5 template variations with dynamic insertions"
                },
                {
                    "rule_id": 9,
                    "name": "Contextual P.S.",
                    "description": "Add relevant P.S. based on focus area",
                    "impact": "Low",
                    "implementation": "Generate P.S. referencing focus area or offering value"
                },
                {
                    "rule_id": 10,
                    "name": "Personalization Scoring",
                    "description": "Calculate personalization quality score",
                    "impact": "Monitoring",
                    "implementation": "Score 1-10 based on factors used",
                    "scoring_factors": [
                        "Company name identified (+2)",
                        "Industry detected (+1)",
                        "Location found (+1)",
                        "Mission found (+1)",
                        "Rich entities (>5) (+1)"
                    ]
                }
            ],
            "best_practices": [
                "Always extract company name from entities before generating email",
                "Detect industry before selecting value propositions",
                "Use mission/vision when available for deeper personalization",
                "Reference location naturally in social proof",
                "Keep focus area mentions relevant and specific",
                "Vary templates to avoid repetitive emails",
                "Calculate personalization score to monitor quality"
            ],
            "example_personalization_flow": {
                "step_1": "Scrape website (homepage + contact + mission pages)",
                "step_2": "Extract entities (company name, location, people)",
                "step_3": "Extract keywords (identify focus areas)",
                "step_4": "Detect industry from keywords",
                "step_5": "Extract mission/vision statements",
                "step_6": "Select industry-appropriate value prop and pain points",
                "step_7": "Generate email using all personalized elements",
                "step_8": "Calculate and log personalization score"
            }
        }
        
        return rules


def demo():
    """Demo the personalization engine"""
    
    # Sample analysis from EntityKeywordExtractor
    sample_analysis = {
        'url': 'https://techvision.com.np',
        'contact_info': {
            'emails': ['info@techvision.com.np'],
            'phones': ['+977-1-4567890']
        },
        'entities': {
            'organizations': ['TechVision Nepal', 'AWS', 'Google Cloud'],
            'people': ['Ram Sharma', 'Sita Poudel'],
            'locations': ['Kathmandu', 'Nepal', 'Singapore'],
            'products': ['CloudPlatform', 'MobileApp'],
            'technologies': [],
            'dates': ['2018'],
            'money': []
        },
        'keywords': [
            ('software development', 0.65),
            ('artificial intelligence', 0.58),
            ('cloud computing', 0.52),
            ('digital transformation', 0.48),
            ('mobile applications', 0.45)
        ],
        'industries': ['technology'],
        'mission': 'We empower businesses through innovative technology solutions.',
        'vision': 'To become the most trusted technology partner in South Asia.',
        'summary': 'Industries: technology | Focus: software development | Locations: Kathmandu'
    }
    
    # Generate personalized email
    engine = PersonalizationEngine()
    
    result = engine.generate_personalized_email(
        analysis=sample_analysis,
        sender_name="Sarah Johnson",
        sender_company="CloudScale Solutions",
        product_name="our DevOps automation platform"
    )
    
    print("\n" + "="*80)
    print("PERSONALIZED EMAIL")
    print("="*80)
    print(f"\nSubject: {result['subject']}")
    print(f"\n{result['body']}")
    
    print("\n" + "="*80)
    print("PERSONALIZATION FACTORS")
    print("="*80)
    for key, value in result['personalization_factors'].items():
        print(f"  {key}: {value}")
    
    # Show personalization rules
    print("\n" + "="*80)
    print("PERSONALIZATION RULES")
    print("="*80)
    rules = engine.generate_personalization_rules()
    print(f"\n{rules['overview']}\n")
    print("Rules:")
    for rule in rules['rules']:
        print(f"\n{rule['rule_id']}. {rule['name']} (Impact: {rule['impact']})")
        print(f"   {rule['description']}")


if __name__ == '__main__':
    demo()

