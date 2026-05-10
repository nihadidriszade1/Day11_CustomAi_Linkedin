"""
linkedin_engine.py — LinkedIn Viral Growth Architect Engine
============================================================
Core AI logic for generating high-engagement LinkedIn posts.
Uses LangChain with Groq (Llama 3.3 70B) for content generation.

Key Features:
- Few-shot prompting with viral LinkedIn post examples
- Tone-specific content generation (Professional, Storytelling, etc.)
- Unicode formatting (bold, italic) for LinkedIn compatibility
- Automatic trending hashtag generation
- Audience-adaptive content strategies
"""

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from typing import Generator


# ──────────────────────────────────────────────
# Unicode Formatting Utilities
# ──────────────────────────────────────────────
# LinkedIn does not support standard Markdown.
# We use Unicode Mathematical Alphanumeric Symbols
# to achieve bold/italic formatting.

BOLD_MAP = {}
ITALIC_MAP = {}

# Build bold mapping (Mathematical Bold)
_bold_upper_start = 0x1D400
_bold_lower_start = 0x1D41A
_bold_digit_start = 0x1D7CE

for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
    BOLD_MAP[c] = chr(_bold_upper_start + i)
for i, c in enumerate("abcdefghijklmnopqrstuvwxyz"):
    BOLD_MAP[c] = chr(_bold_lower_start + i)
for i, c in enumerate("0123456789"):
    BOLD_MAP[c] = chr(_bold_digit_start + i)

# Build italic mapping (Mathematical Italic)
_italic_upper_start = 0x1D434
_italic_lower_start = 0x1D44E

for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
    ITALIC_MAP[c] = chr(_italic_upper_start + i)
for i, c in enumerate("abcdefghijklmnopqrstuvwxyz"):
    # 'h' is a special case in Unicode math italic
    if c == 'h':
        ITALIC_MAP[c] = chr(0x210E)
    else:
        ITALIC_MAP[c] = chr(_italic_lower_start + i)


def to_unicode_bold(text: str) -> str:
    """Convert text to Unicode bold characters."""
    return "".join(BOLD_MAP.get(c, c) for c in text)


def to_unicode_italic(text: str) -> str:
    """Convert text to Unicode italic characters."""
    return "".join(ITALIC_MAP.get(c, c) for c in text)


# ──────────────────────────────────────────────
# Few-Shot Examples for Viral LinkedIn Posts
# ──────────────────────────────────────────────

FEW_SHOT_EXAMPLES = {
    "Professional": """
EXAMPLE POST (Professional Tone):
---
I got rejected from 47 job applications in 2 months.

Then I changed ONE thing in my approach.

Here's what happened:

Instead of mass-applying, I did this:

→ Researched 5 companies deeply
→ Connected with hiring managers directly
→ Shared value before asking for anything
→ Customized every single application

The result?

3 interviews in 1 week.
2 offers in 2 weeks.

The job market isn't broken.
Your strategy might be.

Stop spraying and praying.
Start being intentional.

What's one thing you changed in your job search that made all the difference?

#CareerGrowth #JobSearch #Networking #ProfessionalDevelopment #HiringTips
---
""",

    "Storytelling": """
EXAMPLE POST (Storytelling Tone):
---
3 years ago, I was sitting in a coffee shop, staring at my laptop.

My startup had just failed.
My savings were almost gone.
I had no idea what to do next.

A stranger sat next to me and asked:
"You look like you're carrying the weight of the world."

I laughed and said, "Just a failed business."

He smiled and said something I'll never forget:

"Every successful founder I know has at least one failure they never talk about."

That conversation changed everything for me.

I stopped seeing failure as an ending.
I started seeing it as education.

Today, my second startup just crossed $1M ARR.

The lesson?

Your worst chapter isn't your whole story.
It's just the plot twist.

Have you ever had a random conversation that changed your perspective?

#Entrepreneurship #StartupLife #FailForward #Resilience #FounderJourney
---
""",

    "Controversial": """
EXAMPLE POST (Controversial Tone):
---
Unpopular opinion:

Most "productivity hacks" are making you LESS productive.

Here's why:

You don't need another app.
You don't need another system.
You don't need to wake up at 4 AM.

What you actually need:

→ Fewer priorities, not more tools
→ Deep work blocks, not Pomodoro timers
→ Saying "no" more, not optimizing your "yes"

The productivity industry is worth $4.4 billion.

And most people are more overwhelmed than ever.

Maybe the problem isn't that you're not productive enough.

Maybe the problem is that you're doing too many things that don't matter.

Agree or disagree? I'd love to hear your take.

#Productivity #Leadership #WorkLifeBalance #Controversial #RealTalk
---
""",

    "Educational": """
EXAMPLE POST (Educational Tone):
---
I've reviewed 500+ resumes this year.

Here are 7 mistakes that get you instantly rejected:

1. Generic objective statements
   → Replace with a specific value proposition

2. Listing responsibilities instead of achievements
   → Use: "Increased X by Y% through Z"

3. No keywords from the job description
   → ATS filters out 75% of resumes before humans see them

4. More than 2 pages
   → Recruiters spend 7.4 seconds on first scan

5. Unprofessional email address
   → Get a simple firstname.lastname@gmail.com

6. No LinkedIn profile link
   → 87% of recruiters check LinkedIn

7. Typos and formatting inconsistencies
   → One typo = -50% callback rate

Save this for your next application. ♻️

Which of these surprised you the most?

#Resume #CareerAdvice #JobSearch #Recruiting #HiringTips
---
""",

    "Minimalist": """
EXAMPLE POST (Minimalist Tone):
---
The best advice I ever got:

"Stop planning. Start doing."

3 words that changed everything.

That's it. That's the post.

What's the shortest advice that had the biggest impact on you?

#Motivation #Mindset #Action #Growth #Simplicity
---
"""
}


# ──────────────────────────────────────────────
# Audience Strategy Mapping
# ──────────────────────────────────────────────

AUDIENCE_STRATEGIES = {
    "Recruiter / HR": (
        "Recruiters and HR professionals value data-driven insights, "
        "industry benchmarks, and actionable takeaways about talent acquisition, "
        "workplace culture, and leadership. Use metrics and statistics when possible. "
        "Reference common pain points like talent retention, skill gaps, and employer branding."
    ),
    "Developer / Engineer": (
        "Developers and engineers appreciate technical depth, code analogies, "
        "and practical problem-solving content. They value authenticity over corporate speak. "
        "Use programming metaphors, reference open-source culture, and discuss real technical "
        "challenges. Avoid buzzwords and keep the tone genuine."
    ),
    "Founder / CEO": (
        "Founders and CEOs are interested in strategic thinking, growth metrics, "
        "fundraising insights, and leadership lessons. They resonate with vulnerability "
        "about the entrepreneurial journey. Include numbers (ARR, growth rates) when "
        "relevant and talk about decisions, trade-offs, and scaling challenges."
    ),
    "Marketer": (
        "Marketers love data about campaign performance, audience engagement, "
        "and creative strategies. They appreciate A/B testing results, conversion "
        "metrics, and innovative approaches to content distribution. Use marketing "
        "frameworks and reference platform algorithm changes."
    ),
    "Student / Job Seeker": (
        "Students and job seekers are looking for career guidance, skill development "
        "tips, and real-world insights. They value mentorship-style content, "
        "step-by-step guides, and honest perspectives on breaking into the industry. "
        "Be encouraging but realistic."
    ),
    "General Professional": (
        "A broad professional audience values universal themes: productivity, "
        "career growth, leadership, and personal development. Use relatable "
        "anecdotes and keep content accessible. Avoid jargon and focus on "
        "lessons that apply across industries."
    )
}


# ──────────────────────────────────────────────
# Length Configuration
# ──────────────────────────────────────────────

LENGTH_CONFIG = {
    "Short": {
        "words": "80-120",
        "description": "Qısa və təsirli. 5-8 sətir. Bir əsas fikir.",
        "instruction": (
            "Keep the post VERY short. Maximum 80-120 words. "
            "Use minimal sentences. Make every word count. "
            "The post should be punchy and impactful."
        )
    },
    "Medium": {
        "words": "150-250",
        "description": "Orta uzunluq. 10-15 sətir. Ətraflı izah.",
        "instruction": (
            "Write a medium-length post. Around 150-250 words. "
            "Include a strong hook, body with 3-5 key points, and a CTA. "
            "Balance depth with readability."
        )
    },
    "Long": {
        "words": "300-450",
        "description": "Dərin və ətraflı. 20+ sətir. Story + dərslər.",
        "instruction": (
            "Write a comprehensive long-form post. Around 300-450 words. "
            "Include a compelling hook, detailed story/analysis with multiple sections, "
            "bullet points for scannability, and a strong CTA. "
            "This should feel like a mini-article."
        )
    }
}


# ──────────────────────────────────────────────
# AI Engine Class
# ──────────────────────────────────────────────

class LinkedInAIEngine:
    """
    Core AI engine for generating LinkedIn posts.
    Uses Groq (Llama 3.3 70B) via LangChain with
    few-shot prompting and audience-adaptive strategies.
    """

    def __init__(self, api_key: str, model: str = "llama-3.3-70b-versatile"):
        self.llm = ChatGroq(
            api_key=api_key,
            model_name=model,
            temperature=0.8,
            max_tokens=2048,
            streaming=True
        )
        self.parser = StrOutputParser()

    def generate_post_stream(
        self,
        topic: str,
        tone: str,
        audience: str,
        length: str,
        extra_instructions: str = ""
    ) -> Generator[str, None, None]:
        """
        Generate a LinkedIn post using streaming.
        Yields chunks of the generated text.
        """

        few_shot = FEW_SHOT_EXAMPLES.get(tone, FEW_SHOT_EXAMPLES["Professional"])
        audience_strategy = AUDIENCE_STRATEGIES.get(audience, AUDIENCE_STRATEGIES["General Professional"])
        length_cfg = LENGTH_CONFIG.get(length, LENGTH_CONFIG["Medium"])

        system_prompt = f"""You are an elite LinkedIn Ghostwriter and Content Strategist with 10+ years of experience crafting viral posts for top industry leaders. Your posts consistently generate 10,000+ impressions and 500+ engagements.

YOUR CORE PRINCIPLES:
1. HOOK MASTERY: The first 2 lines MUST create an irresistible curiosity gap that forces readers to click "See more". Use pattern interrupts, bold claims, or emotional triggers.
2. SCANNABLE FORMATTING: Use short paragraphs (1-2 sentences max), strategic line breaks, bullet points (→), and white space. NO wall of text.
3. EMOTIONAL RESONANCE: Every post should make the reader FEEL something — surprise, inspiration, curiosity, or urgency.
4. LINKEDIN ALGORITHM OPTIMIZATION: 
   - NEVER include external links in the post body (suggest putting links in comments instead)
   - Use line breaks to increase dwell time
   - End with a question to boost comments
   - Aim for genuine engagement, not spam-like patterns
5. UNICODE FORMATTING: Since LinkedIn doesn't support Markdown, use these Unicode techniques for emphasis:
   - Use 𝗕𝗼𝗹𝗱 text (Mathematical Bold Unicode) for key terms sparingly
   - Use → for bullet points instead of •
   - Use ━━━ for section dividers if needed
   - Use relevant emojis strategically (not excessively)

TONE: {tone}
The post should follow this tone and style. Study the example below and match its energy:

{few_shot}

TARGET AUDIENCE STRATEGY:
{audience_strategy}

LENGTH REQUIREMENT:
{length_cfg['instruction']}
Target word count: {length_cfg['words']} words.

IMPORTANT STRUCTURE RULES:
1. HOOK (First 2 lines): Must be so compelling that readers HAVE to click "See more". Use one of these hook formulas:
   - Contrarian statement: "Everyone says X. They're wrong."
   - Personal story opener: "X years ago, I [dramatic event]."
   - Shocking statistic: "[Number] that will change how you think about [topic]."
   - Direct challenge: "Stop doing X. Here's why."
   - Curiosity gap: "I discovered something that [benefit]. But first..."

2. BODY: Deliver real value. Include:
   - Concrete examples or data points
   - Personal experience or case studies
   - Actionable takeaways (use → bullet points)
   - Short, punchy paragraphs with breathing room

3. CTA (Call to Action): End with ONE of these:
   - An engaging question that drives comments
   - A "save this" or "share with someone who needs this" prompt
   - A profile visit prompt tied to the topic
   - A "follow for more" tied to a content promise

4. HASHTAGS: Add 3-5 relevant, trending hashtags at the very end. Mix:
   - 1-2 broad hashtags (high volume)
   - 2-3 niche hashtags (targeted reach)

CRITICAL: Write the post ONLY. No explanations, no meta-commentary, no "Here's your post:" prefix. Output the raw LinkedIn post text ready to copy and paste.

{f"ADDITIONAL INSTRUCTIONS: {extra_instructions}" if extra_instructions else ""}"""

        user_prompt = f"""Write a viral LinkedIn post about the following topic/idea:

TOPIC: {topic}

Remember:
- Match the {tone} tone perfectly
- Target {audience} audience
- Keep it {length} length ({length_cfg['words']} words)
- Start with an irresistible hook
- Make it scannable with white space
- End with a strong CTA
- Add 3-5 trending hashtags
- NO external links in the post body
- Use Unicode bold (𝗕𝗼𝗹𝗱) sparingly for emphasis
- Write ONLY the post content, nothing else"""

        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", user_prompt)
        ])

        chain = prompt | self.llm | self.parser

        for chunk in chain.stream({"topic": topic}):
            yield chunk

    def improve_hook_stream(self, current_hook: str, tone: str) -> Generator[str, None, None]:
        """Generate 3 alternative hooks for a given post opening."""

        system_prompt = """You are a world-class copywriter specializing in LinkedIn hooks.
Your hooks have generated millions of impressions.

Generate exactly 3 alternative hooks for the given opening lines.
Each hook should use a DIFFERENT psychological trigger:
1. Curiosity Gap
2. Emotional/Story-based
3. Data/Authority-based

Format each hook as:
🎯 Hook 1 (Curiosity):
[hook text - 2 lines max]

🎯 Hook 2 (Emotional):
[hook text - 2 lines max]

🎯 Hook 3 (Authority):
[hook text - 2 lines max]

Make each hook compelling enough to force a "See more" click."""

        user_prompt = f"""Current hook/opening:
"{current_hook}"

Tone: {tone}

Generate 3 powerful alternative hooks. Output ONLY the hooks, nothing else."""

        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", user_prompt)
        ])

        chain = prompt | self.llm | self.parser
        for chunk in chain.stream({}):
            yield chunk

    def analyze_post_stream(self, post_text: str) -> Generator[str, None, None]:
        """Analyze a LinkedIn post and provide optimization suggestions."""

        system_prompt = """You are a LinkedIn Content Analyst with deep knowledge of the LinkedIn algorithm and engagement psychology.

Analyze the given LinkedIn post and provide:

📊 𝗘𝗻𝗴𝗮𝗴𝗲𝗺𝗲𝗻𝘁 𝗦𝗰𝗼𝗿𝗲: X/10
Rate the post's potential for engagement.

🎯 𝗛𝗼𝗼𝗸 𝗔𝗻𝗮𝗹𝘆𝘀𝗶𝘀:
- Is the hook compelling enough for a "See more" click?
- Specific improvement suggestion

📐 𝗙𝗼𝗿𝗺𝗮𝘁𝘁𝗶𝗻𝗴:
- Is the post scannable?
- White space usage assessment
- Line length and readability

💡 𝗧𝗼𝗽 𝟯 𝗜𝗺𝗽𝗿𝗼𝘃𝗲𝗺𝗲𝗻𝘁𝘀:
1. [Most impactful change]
2. [Second improvement]
3. [Third improvement]

⚠️ 𝗔𝗹𝗴𝗼𝗿𝗶𝘁𝗵𝗺 𝗪𝗮𝗿𝗻𝗶𝗻𝗴𝘀:
- Flag any practices that might hurt reach (external links, excessive hashtags, etc.)

Be specific, actionable, and data-informed in your analysis."""

        user_prompt = f"""Analyze this LinkedIn post:

---
{post_text}
---

Provide a detailed analysis with specific, actionable improvements."""

        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", user_prompt)
        ])

        chain = prompt | self.llm | self.parser
        for chunk in chain.stream({}):
            yield chunk
