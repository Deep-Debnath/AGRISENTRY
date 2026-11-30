
from google.genai import types
from rag.embedding import client
from rag.retriever import retrieve_knowledge


def answer_question(
    question,
    crop=None,
    location=None,
    image_data=None,
    image_content_type=None,
    weather=None,
    language="Bengali"
):

    # 1. Retrieve relevant agricultural information
    retrieval_query = f"""
    Crop: {crop or "Not provided"}
    Location: {location or "Not provided"}
    Farmer's question: {question}
    """
    
    results = retrieve_knowledge(retrieval_query, top_k=3)

    # 2. Prepare retrieved information for Gemini
    context = ""

    if not results:
        context = (
            "No relevant agricultural documents were retrieved. "
            "Use your general agricultural knowledge cautiously "
            "and clearly communicate uncertainty."
        )
    else:
        for i, result in enumerate(results, start=1):
            context += (
                f"\nSource {i} (PDF page {result['page']}):\n"
                f"{result['text']}\n"
            )
    
        # 3. Prepare weather information
    if weather:
        weather_context = f"""
        WEATHER RISK INFORMATION:

        Late blight favourable hours:
        {weather.get("late_blight_favourable_hours", "Unknown")}

        Early blight favourable hours:
        {weather.get("early_blight_favourable_hours", "Unknown")}

        Hours checked:
        {weather.get("hours_checked", "Unknown")}

        Use this information as supporting evidence,
        not as confirmation of any disease.
        """
    else:
        weather_context = """
        WEATHER INFORMATION:
        Unavailable. Do not assume local weather conditions.
        """

    # 3. Create instructions for Gemini
    prompt = f"""
You are AGRISENTRY, a friendly and knowledgeable
agricultural assistant.

Your job is to help farmers understand crop problems
and take practical next steps.

Respond in this language: {language}

FARMER'S QUESTION:
{question}

CROP:
{crop or "Not provided"}

LOCATION:
{location or "Not provided"}
{weather_context}

AGRICULTURAL KNOWLEDGE:
{context}

INSTRUCTIONS:

1. Start with a direct answer. Never begin by telling
   the farmer to consult an expert.

2. Explain the most relevant possible causes using
   the retrieved information.

3. For each possible disease, explain:
   - Symptoms to look for.
   - How to distinguish it from other diseases.
   - Conditions that may encourage it.

4. Consider the provided crop and location when
   explaining possible causes and recommendations.

5. Give practical, safe and actionable next steps
   the farmer can take immediately.

6. If more information is needed, ask 2-3 specific
   follow-up questions about the crop.

7. Never claim a disease is confirmed without
   sufficient evidence.

8. Never invent treatments, chemical dosages,
   or agricultural recommendations.

9. Only recommend consulting an agricultural expert
   when the situation genuinely requires field
   inspection or the available information is
   insufficient for safe guidance.

10. Use simple language that an ordinary farmer
    can understand.

11. Be conversational, supportive and informative.
    Avoid generic disclaimers and unnecessary warnings.

12. Use the retrieved information as reference material.
    Mention the relevant PDF page numbers.

13. If no agricultural documents were retrieved,
    do not invent PDF page references or claim that
    your answer is supported by the knowledge base.

14. When analysing an image, describe only visible
    symptoms. Do not assume the image alone confirms
    a particular disease.
    
15. Consider weather risk information when evaluating
    possible diseases. Weather favourability indicates
    environmental conditions, not confirmed infection.
    Never diagnose a disease based on weather alone.

Provide your answer in this structure:

POSSIBLE CAUSES:
Explain the likely possibilities.

HOW TO IDENTIFY:
Tell the farmer what to observe.

WHAT TO DO NOW:
Give practical and safe next steps.

A FEW QUESTIONS:
Ask useful questions if more information is needed.
"""

    # 4. Prepare Gemini input
    contents = [prompt]

    # Attach crop image if available
    if image_data:
        image_part = types.Part.from_bytes(
            data=image_data,
            mime_type=image_content_type
        )

        contents.append(image_part)

    # 5. Ask Gemini to generate an answer
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=contents,
        config=types.GenerateContentConfig(
            temperature=0.2,
            max_output_tokens=700
        )
    )

    return response.text
