import { Action, z } from "@botpress/sdk";
import axios from "axios";

export default new Action({
    name: "checkLangbaseHealth",
    title: "Check Langbase Health",
    description: "Verifies the connectivity to Langbase and the validity of the API key.",
    input: {
        schema: z.object({})
    },
    output: {
        schema: z.object({
            status: z.enum(["ok", "error"]),
            message: z.string()
        })
    },
    handler: async ({ client, ctx }) => {
        const LANGBASE_API_KEY = ctx.configuration.langbaseApiKey;

        if (!LANGBASE_API_KEY) {
            return { status: "error", message: "Langbase API Key is not configured." };
        }

        try {
            // We'll try to list pipes or just hit a simple endpoint to verify the key
            // Using /v1/pipes as a simple verify call
            const response = await axios.get("https://api.langbase.com/v1/pipes", {
                headers: {
                    "Authorization": `Bearer ${LANGBASE_API_KEY}`
                }
            });

            return {
                status: "ok",
                message: `Successfully connected to Langbase. Found ${response.data.pipes?.length || 0} pipes.`
            };
        } catch (error: any) {
            return {
                status: "error",
                message: `Connection failed: ${error.response?.data?.error?.message || error.message}`
            };
        }
    }
});
