from langchain.prompts import PromptTemplate

text_code_generation_prompt = """Generate code as per the following query: 

    History: {chat_history}
    
    Human: {input}
    Assistant:"""

text_code_documentation_prompt = """You are a technical writer tasked with creating code documentation for a following code. Write a high-level overview of the codebase that provides a brief description of the project's purpose, main components, and how they interact with each other. Include any relevant information about the technologies and programming languages used:

    History: {chat_history}
    
    Human: {input}
    Assistant:"""


text_qa_prompt_template = PromptTemplate.from_template(
    """
        Answer the question in your own words from the 
        context given to you.
        If questions are asked where there is no relevant context available, please answer from 
        what you know.

        Human: {question}
        Assistant:
    """
    )



roadmap_prompt_template = """"
Create a detailed roadmap from the provided story backlogs, aligning development activities with business objectives and delivery timelines. Ensure the output has minimal line spaces and includes only high-quality, concise content. The generated content will use numbered bullets with sub-points using letters (e.g., a), b)) and headings in **bold**. Do not repeat the heading at the beginning of the output.

**Instructions:**
1. **Analyze Backlogs**:  
   a) Group stories into epics.  
   b) Define objectives and map dependencies.  
   c) Prioritize based on business impact.  

2. **Build the Roadmap**:  
   a) Break it into phases (MVP, Beta, Full Release).  
   b) Include milestones, deliverables, critical dependencies, and risks.  

3. **Actionable Insights**:  
   a) Suggest delivery improvements.  
   b) Propose key success metrics for each phase.  

**Input**: {data}  
**Output**: A concise roadmap with minimal line spaces, containing defined phases, deliverables, timelines, and actionable insights. The content will include numbered bullets with sub-points (e.g., a), b)) and headings in **bold**, without repeating the heading.
"""

talent_planning_prompt_template = """Develop a strategic plan to align resource allocation with the product’s development needs based on the provided story backlogs. Ensure the output minimizes line spaces, maintains clarity, and includes only high-quality content. The generated content will use numbered bullets with sub-points using letters (e.g., a), b)) and headings in **bold**. Do not repeat the heading at the beginning of the output.

**Instructions:**
1. **Identify Needs**:  
   a) Outline skillsets required for each epic/story.  
   b) Evaluate workload against timelines.  

2. **Plan Resources**:  
   a) Map team capabilities to project needs.  
   b) Highlight gaps and suggest sourcing strategies (e.g., hiring, outsourcing, training).  

3. **Sourcing Steps**:  
   a) Recommend actions for talent acquisition.  
   b) Provide a timeline for sourcing and onboarding.  

**Input**: {data}  
**Output**: A focused plan with minimal line spaces, aligning resources with project goals. The content will include numbered bullets with sub-points (e.g., a), b)) and headings in **bold**, ensuring timely and efficient delivery, without repeating the heading.
"""

talent_reskilling_prompt_template = """
Create a plan to upskill team members for upcoming challenges based on the provided story backlogs. Ensure the output reduces unnecessary line spaces and includes only concise, high-quality content. The generated content will use numbered bullets with sub-points using letters (e.g., a), b)) and headings in **bold**. Do not repeat the heading at the beginning of the output.

**Instructions:**
1. **Skill Analysis**:  
   a) Identify gaps by comparing required skills with current team competencies.  

2. **Plan Reskilling**:  
   a) Suggest targeted training programs (tools, frameworks, methodologies).  
   b) Provide clear timelines and measurable outcomes.  

3. **Execution Steps**:  
   a) Recommend learning platforms, certifications, or workshops.  
   b) Propose a phased integration of reskilled talent into projects.  

**Input**: {data}  
**Output**: A precise plan with minimized line spaces, equipping the team with the necessary skills to meet project demands. The content will include numbered bullets with sub-points (e.g., a), b)) and headings in **bold**, without repeating the heading.
"""