# Prompt Templates - Explained

## What are Prompt Templates?

**Prompt Templates** are like reusable forms for talking to AI. Instead of writing the same type of request over and over, you create a template with blanks that you can fill in later.

## Real-World Analogy: Mad Libs!

Remember Mad Libs? You have a story with blanks:

```
"The [ADJECTIVE] [NOUN] ran [ADVERB] to the [PLACE]."
```

Prompt Templates work the same way:

```
"Write a [TYPE] story about a [CHARACTER] who lives in [SETTING]."
```

## Why Use Templates Instead of Plain Text?

### Without Templates (Repetitive):

```
"Write marketing copy for iPhone targeting young adults"
"Write marketing copy for Tesla targeting professionals" 
"Write marketing copy for Nike shoes targeting athletes"
```

### With Templates (Efficient):

```
Template: "Write marketing copy for {product} targeting {audience}"
Fill in: product="iPhone", audience="young adults"
Fill in: product="Tesla", audience="professionals"
Fill in: product="Nike shoes", audience="athletes"
```

## How Templates Work - Visual Flow

```mermaid
graph TD
    A[Create Template with Variables] --> B[User Fills Variables]
    B --> C[Template + Values = Complete Prompt]
    C --> D[Send to AI]
    D --> E[Get Customized Response]
    
    style A fill:#e3f2fd
    style C fill:#f3e5f5
    style E fill:#e8f5e8
```

## Template Components Breakdown

### 1. **Template Structure**

```
"Create a {type} for {purpose} targeting {audience} with a {tone} tone."
```

### 2. **Variables (the blanks)**

- `{type}` - What you want to create
- `{purpose}` - Why you're creating it
- `{audience}` - Who it's for
- `{tone}` - How it should sound

### 3. **Filled Template**

```
"Create a blog post for education targeting students with a friendly tone."
```

## Our Four Template Types Explained

### 1.  Product Marketing Template

**Purpose**: Create marketing copy for any product

**Template Structure**:

```
Product Name: {product_name}
Target Audience: {target_audience}
Key Features: {key_features}
Tone: {tone}
```

**Example Use**:

- Product: "Smart Watch"
- Audience: "Fitness enthusiasts"
- Features: "Heart rate monitoring, GPS tracking"
- Tone: "Energetic"

**Result**: Professional marketing copy tailored to your specifications!

### 2. Code Explanation Template

**Purpose**: Explain any code in simple terms

**Template Structure**:

```
Programming Language: {language}
Experience Level: {experience_level}
Code: {code}
```

**Example Use**:

- Language: "Python"
- Experience: "Beginner"
- Code: "for i in range(10): print(i)"

**Result**: Clear, level-appropriate explanation of what the code does!

### 3. Email Generator Template

**Purpose**: Write professional emails

**Template Structure**:

```
To: {recipient}
Subject: {subject}
Purpose: {purpose}
Tone: {tone}
Key Points: {key_points}
```

**Example Use**:

- Recipient: "Team Lead"
- Subject: "Project Update"
- Purpose: "Status report"
- Tone: "Professional"
- Points: "Completed tasks, upcoming deadlines"

**Result**: Well-structured, professional email!

### 4. Story Creator Template

**Purpose**: Generate creative stories

**Template Structure**:

```
Genre: {genre}
Main Character: {main_character}
Setting: {setting}
Plot Element: {plot_element}
Word Count: {word_count}
```

**Example Use**:

- Genre: "Science Fiction"
- Character: "A robot"
- Setting: "Mars colony"
- Plot: "Discovery of ancient artifact"
- Words: "500"

**Result**: Engaging story with your specified elements!

## How Our Code Works (Simplified)

### Step 1: Define Template

```python
template = "Write a {type} about {topic} for {audience}"
variables = ["type", "topic", "audience"]
```

### Step 2: User Fills Variables

```python
# User inputs:
type = "blog post"
topic = "artificial intelligence"  
audience = "beginners"
```

### Step 3: Combine Template + Variables

```python
filled_template = "Write a blog post about artificial intelligence for beginners"
```

### Step 4: Send to AI and Get Response

```python
response = ai.generate(filled_template)
```

## Benefits of Using Templates

### 1. **Consistency**

- Same quality every time
- Professional formatting
- No forgotten details

### 2. **Efficiency**

- Reuse templates hundreds of times
- Save time on repetitive tasks
- Focus on content, not structure

### 3. **Customization**

- Adapt to any situation
- Multiple variables for flexibility
- Easy to modify and improve

## Template Effectiveness Comparison

```
Manual Prompting vs Template Prompting

Manual:
Time per prompt: 5-10 minutes
Consistency: Variable (30-70%)
Reusability: Low
Learning curve: High

Templates:
Time per prompt: 1-2 minutes  
Consistency: High (80-95%)
Reusability: Very High
Learning curve: Low
```

## Practical Examples by Profession

### Business Professional

**Use Case**: Client proposals, meeting summaries, project updates
**Template**: "Write a {document_type} for {client} regarding {project} with {timeline}"

### Teacher

**Use Case**: Lesson plans, student feedback, educational content
**Template**: "Create a {grade_level} lesson about {subject} using {teaching_method}"

### Developer

**Use Case**: Code documentation, technical explanations, user guides
**Template**: "Explain {technology} to {audience} with {detail_level} examples"

### Content Creator

**Use Case**: Social media posts, blog articles, video scripts
**Template**: "Write a {content_type} about {topic} for {platform} in {style}"

## Common Mistakes to Avoid

### 1. **Too Many Variables**

❌ Bad: Template with 15+ variables (confusing)
✅ Good: Template with 3-6 variables (manageable)

### 2. **Vague Variables**

❌ Bad: `{thing}`, `{stuff}`, `{content}`
✅ Good: `{product_name}`, `{target_audience}`, `{key_features}`

### 3. **No Context**

❌ Bad: "Write about {topic}"
✅ Good: "Write a {type} about {topic} for {audience} explaining {purpose}"

## Interactive Learning Exercise

Try creating your own template! Fill in the blanks:

```
Template Purpose: _______________
Template Structure: "Create a {_______} for {_______} that {_______}"
Variables: 
1. {_______} - _______________
2. {_______} - _______________  
3. {_______} - _______________
```

Example Answer:

```
Template Purpose: Recipe Creation
Template Structure: "Create a {meal_type} recipe for {dietary_preference} that serves {people_count}"
Variables:
1. {meal_type} - breakfast/lunch/dinner
2. {dietary_preference} - vegetarian/vegan/keto
3. {people_count} - number of servings needed
```

## Template Evolution Process

```
Basic Template → Test with Examples → Gather Feedback → Refine → Perfect Template
     ↓              ↓                    ↓              ↓            ↓
"Write about    "Write marketing     "Add tone        "Include      "Final polished
{topic}"        copy for {product}"   variable"       features"     template"
```

## Advanced Template Techniques

### 1. **Conditional Logic**

```
"Write a {format} about {topic}. 
If {audience} includes 'beginners', use simple language.
If {audience} includes 'experts', include technical details."
```

### 2. **Multi-Step Templates**

```
Step 1: "Analyze {topic} for {purpose}"
Step 2: "Based on the analysis, create {deliverable}"
Step 3: "Format the result for {audience}"
```

### 3. **Context-Aware Templates**

```
"As a {role}, write a {document_type} about {topic} 
considering {constraints} and targeting {outcome}"
```

## Next Steps After Mastering Templates

1. **Chains**: Connect multiple templates together
2. **Memory**: Templates that remember previous conversations
3. **Agents**: AI that chooses which template to use
4. **Custom Functions**: Templates that can execute code

## Key Takeaways

1. **Templates save time** and ensure consistency
2. **Good variable names** make templates easy to use
3. **Start simple** and add complexity gradually
4. **Test templates** with different inputs to refine them
5. **Reusable templates** are valuable assets for any workflow
