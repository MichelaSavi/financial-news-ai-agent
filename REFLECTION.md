# Business Analytics Individual AI Project

*Michela Savi*  
*Student ID: 3261178*

## Reflection

I started this project with a simple theory of value: a financial advisor who receives hundreds of news articles could benefit from an AI agent capable of identifying the few that are genuinely relevant to a specific information need. I believed that combining financial classifications with an understanding of the user's brief could create more value than simply searching for keywords. My objective was not just to automate a task, but to make financial information more accessible, focused and useful.

This was my first experience using Python and coding agents such as OpenCode and Claude Code to build a complete application. Initially, I found it difficult to understand how the different components interacted and how to translate my ideas into precise instructions. I also underestimated how difficult it would be to turn a promising idea into a reliable system. I expected that providing a detailed taxonomy and clear instructions would be enough to obtain good results, but I soon discovered that an agent could produce perfectly valid outputs while misunderstanding the content of an article or the user's actual needs.

The ranking component was particularly challenging. When I noticed that some articles received inappropriate relevance scores, I tried making the scoring instructions more precise. Surprisingly, this sometimes made the results worse. The model became too rigid and penalised articles that were clearly useful but did not satisfy every element of the brief. This experience taught me that writing more detailed prompts does not necessarily mean providing better instructions. I had to reconsider what relevance actually meant from the perspective of the person using the system.

The comparison with the TF-IDF baseline reinforced my initial theory of value. The keyword-based approach failed to select any of the six articles I had identified as most relevant. This suggested that understanding the meaning of a request could offer an advantage over matching words. However, I also learned to distinguish encouraging observations from strong evidence: without the complete human relevance annotations, I cannot quantify that advantage reliably.

Another important lesson came from verification. The Classifier performed differently across categories, while the Extractor sometimes missed information because it did not read the entire article. These problems made me realise that an apparently convincing output, such as a well-written newsletter, can hide mistakes made earlier in the process. I gradually stopped asking only whether the agent produced an answer and started asking whether I could explain and verify how it reached that answer.

Looking back, the most valuable part of the project was not building an automated newsletter, but learning to challenge my own assumptions. My initial theory focused on the value of selecting relevant information; my experience showed that this value depends equally on reliability, transparency and the ability to recognise errors. I now see AI agents less as autonomous systems that can simply be trusted and more as tools whose usefulness must be demonstrated through careful testing and human judgment.
