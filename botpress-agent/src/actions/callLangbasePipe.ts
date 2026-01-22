import { Action, z } from "@botpress/sdk";
import axios from "axios";

export default new Action({
    name: "callLangbasePipe",
    title: "Call Langbase Pipe",
    description: "Executes a specific Langbase Pipe (advisor) based on user intent.",
    input: {
        schema: z.object({
            pipeName: z.enum([
                "documentation-advisor",
                "faq-advisor",
                "pricing-advisor",
                "features-advisor",
                "master-intelligence-advisor"
            ]).describe("The specific Langbase Pipe to call."),
            userMessage: z.string().describe("The message to send to the pipe."),
            conversationId: z.string().optional().describe("Thread ID for memory.")
        })
    },
    output: {
        schema: z.object({
            response: z.string().describe("The raw response from the Langbase Pipe."),
            usage: z.object({
                tokens: z.number().optional()
            }).optional()
        })
    },
    handler: async ({ input, client, ctx }) => {
        // Access the secret from context configuration
        const LANGBASE_API_KEY = ctx.configuration.langbaseApiKey;
        const PIPE_NAME = input.pipeName;

        if (!LANGBASE_API_KEY) {
            throw new Error("Langbase API Key is not configured in Botpress.");
        }

        try {
            // Calling Langbase via REST (Standard sandbox approach)
            const response = await axios.post(
                `https://api.langbase.com/v1/pipes/${PIPE_NAME}/run`,
                {
                    messages: [{ role: "user", content: input.userMessage }],
                    stream: false
                },
                {
                    headers: {
                        "Authorization": `Bearer ${LANGBASE_API_KEY}`,
                        "Content-Type": "application/json"
                    }
                }
            );

            return {
                response: response.data.choices[0].message.content,
                usage: {
                    tokens: response.data.usage?.total_tokens
                }
            };
        } catch (error: any) {
            console.error("Langbase Error:", error.response?.data || error.message);
            throw new Error(`Failed to call Langbase Pipe: ${PIPE_NAME}`);
        }
    }
});
