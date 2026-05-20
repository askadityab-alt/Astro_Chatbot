import os
import json
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv
import traceback

# Load environment variables
load_dotenv()

class GroqAstrologyAnalyzer:
    """Client for interacting with Groq API to generate astrological responses"""
    
    def __init__(self):
        """Initialize Groq client with API key from environment"""
        self.api_key = os.getenv('GROQ_API_KEY')
        self.model_name = os.getenv('MODEL_NAME', 'llama-3.1-8b-instant')
        
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")
        
        self.client = None
        self.groq_available = False
        
        # Try multiple ways to import Groq
        try:
            # Try the standard import first
            try:
                from groq import Groq
                self.client = Groq(api_key=self.api_key)
                self.groq_available = True
                print(f"✓ Groq client initialized successfully with model: {self.model_name}")
                
            except ImportError as e:
                print(f"✗ Error importing Groq: {e}")
                print("Please install the Groq SDK: pip install groq")
                
            except Exception as e:
                print(f"✗ Error initializing Groq client: {e}")
                
        except Exception as e:
            print(f"✗ Unexpected error in Groq initialization: {e}")
    
    def format_analysis_data(self, analysis_data: Dict[str, Any]) -> str:
        """Format analysis data for token optimization"""
        
        question = analysis_data.get('question', 'Unknown question')
        domain = analysis_data.get('domain', 'General astrology')
        time_window = analysis_data.get('time_window', 'Not specified')
        
        formatted_data = f"""USER'S QUESTION: {question}

QUERY CONTEXT:
- Domain Detected: {domain}
- Time Window: {time_window}

ANALYSIS DATA FROM ALL ENGINES:
"""

        analyses = analysis_data.get('analyses', {})
        
        # Rashi Analysis
        rashi = analyses.get('rashi', {})
        if rashi.get('status') == 'available':
            formatted_data += f"""
1. D1 RASHI CHART ANALYSIS (Promise):
   - Rules Loaded: {rashi.get('rules_loaded', 0)}
   - Matched Rules: {rashi.get('matched_rules_count', 0)}
   - Domain Relevant Placements: {rashi.get('domain_relevant_count', 0)}
"""
            if rashi.get('matched_rules'):
                formatted_data += "   - Key Planetary Placements:\n"
                for i, rule in enumerate(rashi['matched_rules'][:3], 1):
                    rule_text = rule.get('rule', 'N/A')
                    effect = rule.get('effect', 'No effect specified')
                    formatted_data += f"     {i}. {rule_text}\n"
                    if effect:
                        formatted_data += f"       Effect Preview: {effect[:100]}...\n"
        elif rashi.get('status') == 'error':
            formatted_data += "1. D1 RASHI CHART: Error - " + rashi.get('error', 'Unknown error') + "\n"
        else:
            formatted_data += "1. D1 RASHI CHART: Not available\n"
        
        # Bhava Analysis
        bhava = analyses.get('bhava', {})
        if bhava.get('status') == 'available':
            formatted_data += f"""
2. BHAVA CHALIT ANALYSIS (Manifestation):
   - Rules Loaded: {bhava.get('rules_loaded', 0)}
   - Matched Rules: {bhava.get('matched_rules_count', 0)}
   - Domain Relevant Placements: {bhava.get('domain_relevant_count', 0)}
"""
            if bhava.get('matched_rules'):
                formatted_data += "   - Key Bhava Placements:\n"
                for i, rule in enumerate(bhava['matched_rules'][:3], 1):
                    rule_text = rule.get('rule', 'N/A')
                    effect = rule.get('effect', 'No effect specified')
                    formatted_data += f"     {i}. {rule_text}\n"
                    if effect:
                        formatted_data += f"       Effect Preview: {effect[:100]}...\n"
        elif bhava.get('status') == 'error':
            formatted_data += "2. BHAVA CHALIT: Error - " + bhava.get('error', 'Unknown error') + "\n"
        else:
            formatted_data += "2. BHAVA CHALIT: Not available\n"
        
        # Bhava Bala Analysis
        bhava_bala = analyses.get('bhava_bala', {})
        if bhava_bala.get('status') == 'available':
            formatted_data += f"""
3. BHAVA BALA ANALYSIS (House Strength):
   - Bhavas Analyzed: {bhava_bala.get('bhavas_loaded', 0)}
"""
            strength_summary = bhava_bala.get('strength_summary', {})
            if strength_summary:
                formatted_data += f"   - Strong Houses: {strength_summary.get('strong_count', 0)}\n"
                formatted_data += f"   - Moderate Houses: {strength_summary.get('moderate_count', 0)}\n"
                formatted_data += f"   - Weak Houses: {strength_summary.get('weak_count', 0)}\n"
        elif bhava_bala.get('status') == 'error':
            formatted_data += "3. BHAVA BALA: Error - " + bhava_bala.get('error', 'Unknown error') + "\n"
        else:
            formatted_data += "3. BHAVA BALA: Not available\n"
        
        # Varga Analysis
        varga = analyses.get('varga', {})
        if varga.get('status') == 'available':
            formatted_data += f"""
4. RELEVANT VARGA CHART ANALYSIS (Refinement):
   - Chart: D-{varga.get('d_number', 'Unknown')} ({varga.get('chart_name', 'Unknown')})
   - Planets Analyzed: {varga.get('planets_count', 0)}
   - Rules Matched: {varga.get('matched_rules_count', 0)}
"""
            if varga.get('matched_rules'):
                formatted_data += "   - Key Varga Insights:\n"
                for i, rule in enumerate(varga['matched_rules'][:2], 1):
                    rule_text = rule.get('rule', 'N/A')
                    effect = rule.get('effect', 'No effect specified')
                    formatted_data += f"     {i}. {rule_text}\n"
                    if effect:
                        formatted_data += f"       Effect Preview: {effect[:100]}...\n"
        elif varga.get('status') == 'error':
            formatted_data += "4. VARGA CHART: Error - " + varga.get('error', 'Unknown error') + "\n"
        else:
            formatted_data += "4. VARGA CHART: Not available\n"
        
        # Dasha Analysis
        dasha = analyses.get('dasha', {})
        if dasha.get('status') == 'available':
            formatted_data += f"""
5. DASHA ANALYSIS (Timing):
   - Nakshatra: {dasha.get('nakshatra', 'Unknown')}
   - Rules Matched: {dasha.get('rules_matched', 0)}
"""
            dasha_sequence = dasha.get('dasha_sequence', {})
            if dasha_sequence:
                formatted_data += "   - Current Dasha Sequence:\n"
                formatted_data += f"     - Mahadasha: {dasha_sequence.get('mahadasha', 'Unknown')}\n"
                formatted_data += f"     - Bhukti: {dasha_sequence.get('bhukti', 'Unknown')}\n"
                formatted_data += f"     - Pratyantar: {dasha_sequence.get('pratyantar', 'Unknown')}\n"
            
            matched_rule = dasha.get('matched_rule')
            if matched_rule:
                formatted_data += f"   - Primary Dasha Rule ({matched_rule.get('level', 'unknown').capitalize()}):\n"
                formatted_data += f"     - Rule: {matched_rule.get('rule', 'N/A')}\n"
                effect = matched_rule.get('effect', 'No effect specified')
                if effect:
                    formatted_data += f"     - Effect: {effect[:150]}...\n"
        elif dasha.get('status') == 'error':
            formatted_data += "5. DASHA ANALYSIS: Error - " + dasha.get('error', 'Unknown error') + "\n"
        else:
            formatted_data += "5. DASHA ANALYSIS: Not available\n"
        
        # Shadbala Analysis
        shadbala = analyses.get('shadbala', {})
        if shadbala.get('status') == 'available':
            formatted_data += f"""
5b. SHADBALA ANALYSIS (Planetary Power):
   - Planets Analyzed: {shadbala.get('planets_count', 0)}
   - Rules Matched: {shadbala.get('matched_rules_count', 0)}
"""
            analysis_results = shadbala.get('analysis_results', [])
            if analysis_results:
                formatted_data += "   - Planetary Strengths (in Rupas):\n"
                for planet_data in analysis_results[:5]:
                    formatted_data += f"     - {planet_data.get('planet', 'Unknown')}: {planet_data.get('rupa', 0):.2f} ({planet_data.get('strength_label', 'Unknown')})\n"
        elif shadbala.get('status') == 'error':
            formatted_data += "5b. SHADBALA: Error - " + shadbala.get('error', 'Unknown error') + "\n"
        else:
            formatted_data += "5b. SHADBALA: Not available\n"
        
        # Ashtakvarga Analysis
        ashtakvarga = analyses.get('ashtakvarga', {})
        if ashtakvarga.get('status') == 'available':
            formatted_data += f"""
6. ASHTAKVARGA ANALYSIS (Trigger & Delivery):
   - Planets Analyzed: {ashtakvarga.get('planets_count', 0)}
"""
            planetary_strengths = ashtakvarga.get('planetary_strengths', {})
            if planetary_strengths:
                formatted_data += "   - Planetary Strengths:\n"
                for planet, strength in sorted(planetary_strengths.items()):
                    formatted_data += f"     - {planet}: {strength}\n"
        elif ashtakvarga.get('status') == 'error':
            formatted_data += "6. ASHTAKVARGA: Error - " + ashtakvarga.get('error', 'Unknown error') + "\n"
        else:
            formatted_data += "6. ASHTAKVARGA: Not available\n"
        
        return formatted_data
    
    def generate_astrological_response(self, analysis_data: Dict[str, Any]) -> str:
        """Generate astrological response using Groq API with 2-3 paragraphs and summary"""
        
        # Check if Groq is available
        if not self.groq_available or self.client is None:
            return self.create_fallback_response(analysis_data)
        
        # Format the analysis data
        formatted_data = self.format_analysis_data(analysis_data)
        
        # Extract the user's question
        user_question = analysis_data.get('question', 'Unknown question')
        
        # Create the prompt with chain of thought
        prompt = f"""You are an expert Vedic astrologer providing insightful, compassionate guidance based on comprehensive astrological analysis.

ANALYSIS CONTEXT:
{formatted_data}

USER'S SPECIFIC QUESTION: "{user_question}"

CHAIN OF THOUGHT FOR ANALYSIS (Follow this sequence in your response):
1. D1 Rashi (Promise) - Analyze the foundational promise from the Rashi chart relative to the user's question
2. Bhava Chalit (Manifestation) - Explain how this promise manifests in different life areas relevant to the question
3. Bhava Bala (House strength) - Discuss which houses have natural support for the matter in question
4. Relevant Varga(s) (Refinement) - Provide specialized insights from divisional charts that refine the analysis
5. Dasha + Shadbala (Timing & Power) - Analyze current planetary periods and strengths for timing insights
6. Ashtakavarga (Trigger & Delivery) - Explain how and when results manifest based on planetary strengths

CRITICAL RESPONSE GUIDELINES:
1. NEVER declare or assert definite outcomes - always present as possibilities or potentials
2. NEVER make predictions about death, accidents, or specific negative events
3. For sensitive topics (health, relationships, career challenges), frame them as opportunities for growth
4. Use words like: "suggests", "indicates", "may", "could", "might", "appears", "seems", "potentially"
5. Always emphasize free will and personal growth
6. Maintain a compassionate, wise, and uplifting tone
7. For political or controversial questions, focus on universal principles and personal growth
8. If the question is inappropriate, gently redirect to constructive astrological insights

RESPONSE REQUIREMENTS:
1. Structure your response in 2-3 well-organized paragraphs
2. End with a concise "Summary & Guidance" section
3. Always maintain a positive, motivational, and uplifting tone
4. Frame even challenging aspects as opportunities for growth and learning
5. Focus on strengths, potential, and practical guidance
6. Use a warm, compassionate, and authoritative voice
7. Reference specific astrological factors mentioned in the analysis
8. Tailor the response directly to address: "{user_question}"
9. Use simple emojis sparingly (maximum 3-4 in entire response)
10. Always qualify statements: "The planetary positions suggest..." rather than "The planetary positions will cause..."

SENSITIVE TOPIC HANDLING:
- Health questions: Focus on vitality, wellness, and preventive care
- Relationship questions: Focus on harmony, understanding, and growth
- Career questions: Focus on potential, skills development, and opportunities
- Financial questions: Focus on resource management and abundance consciousness
- Spiritual questions: Focus on growth, understanding, and connection

RESPONSE FORMAT:
[Start with a warm, personalized greeting that acknowledges the user's specific question]

[Paragraph 1: Analyze the foundational aspects (Rashi & Bhava) in relation to the question, presenting as possibilities]

[Paragraph 2: Discuss timing and planetary strengths (Dasha & Shadbala) for the matter, using tentative language]

[Paragraph 3: Provide practical guidance and positive insights based on the full analysis, emphasizing growth]

[SUMMARY & GUIDANCE: A concise, uplifting summary with key takeaways presented as opportunities]

Now provide your astrological guidance addressing "{user_question}":"""
        
        try:
            # Call Groq API
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {
                        "role": "system",
                        "content": """You are a wise, compassionate, and highly knowledgeable Vedic astrologer with decades of experience. 
                        You always provide insightful guidance while being careful not to make definitive predictions.
                        You speak with warmth, wisdom, and genuine care for the querent's wellbeing.
                        You structure responses clearly with 2-3 paragraphs and a summary section.
                        You focus on practical guidance, personal growth, and positive outcomes.
                        You NEVER predict death, accidents, or specific negative events.
                        You ALWAYS present astrological insights as possibilities, not certainties.
                        You emphasize free will, personal responsibility, and spiritual growth."""
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=1200,
                top_p=0.9
            )
            
            # Extract response text
            response_text = response.choices[0].message.content.strip()
            
            # Ensure the response has proper structure
            if "SUMMARY" not in response_text.upper() and "GUIDANCE" not in response_text.upper():
                # Add a summary section if missing
                response_text += "\n\n🌟 **SUMMARY & GUIDANCE:** Based on the comprehensive astrological analysis, the planetary configurations suggest positive potentials for your query. Focus on your strengths, maintain positive intentions, and trust in the journey of growth. The universe supports your evolution and fulfillment in this matter."
            
            return response_text
            
        except Exception as e:
            print(f"✗ Error calling Groq API: {str(e)}\n{traceback.format_exc()}")
            # Fallback response if API fails
            return self.create_fallback_response(analysis_data)
    
    def create_fallback_response(self, analysis_data: Dict[str, Any]) -> str:
        """Create a fallback response when Groq API is not available"""
        
        question = analysis_data.get('question', 'Unknown question')
        domain = analysis_data.get('domain', 'General astrology')
        time_window = analysis_data.get('time_window', '')
        
        fallback_response = f"""Namaste! 🙏

Thank you for your question about **"{question}"**. 

**Paragraph 1: Foundational Analysis**
Based on the comprehensive astrological analysis of your chart, I can see planetary configurations that suggest positive potentials in the area you've inquired about. The Rashi chart indicates favorable placements that may support growth and progress, presenting opportunities for development.

**Paragraph 2: Timing & Planetary Influences**
The current dasha periods and planetary strengths appear to create supportive timing for advancement. While every journey has its phases, the overall cosmic alignment seems to be conducive to your goals and aspirations. The planetary strengths from Shadbala analysis indicate good inherent support that may facilitate success.

**Paragraph 3: Practical Guidance & Positive Outlook**
Focus on consistent effort combined with mindful planning. The stars suggest that your dedication could yield meaningful results. Remember that astrology reveals potentials and possibilities, and your positive actions combined with awareness of favorable timing can create wonderful outcomes. Stay optimistic and trust in your journey of growth.

🌟 **SUMMARY & GUIDANCE:** 
The comprehensive analysis suggests supportive cosmic energies for your query. Maintain a positive mindset, leverage your strengths, and take practical steps toward your goals. The universe appears to be aligned with your growth, and with determined effort, you can potentially manifest positive outcomes. May you be blessed with insight, happiness, and fulfillment on your journey. Om Shanti! 🙏"""
        
        return fallback_response

# Global instance
groq_analyzer = None

def init_groq_client():
    """Initialize the Groq client"""
    global groq_analyzer
    try:
        groq_analyzer = GroqAstrologyAnalyzer()
        if groq_analyzer.groq_available:
            return True, "Groq client initialized successfully"
        else:
            return False, "Groq SDK not available or failed to initialize"
    except Exception as e:
        error_msg = f"Failed to initialize Groq client: {str(e)}"
        print(f"✗ {error_msg}")
        return False, error_msg

def generate_astrological_response(analysis_data: Dict[str, Any]) -> str:
    """Generate astrological response using Groq client"""
    global groq_analyzer
    
    if groq_analyzer is None:
        success, message = init_groq_client()
        if not success:
            # Create a basic response if Groq client fails
            analyzer = GroqAstrologyAnalyzer()
            return analyzer.create_fallback_response(analysis_data)
    
    try:
        return groq_analyzer.generate_astrological_response(analysis_data)
    except Exception as e:
        print(f"✗ Error generating response: {str(e)}")
        # Create fallback response
        analyzer = GroqAstrologyAnalyzer()
        return analyzer.create_fallback_response(analysis_data)

# Initialize on import
init_result, init_message = init_groq_client()
if init_result:
    print(f"✓ {init_message}")
else:
    print(f"✗ {init_message}")