import { Agent } from "@botpress/sdk";
import callLangbasePipe from "./src/actions/callLangbasePipe";
import checkLangbaseHealth from "./src/actions/checkLangbaseHealth";
import { z } from "zod";

export default new Agent({
    name: "PrevIA-Orchestrator",
    description: "Advanced Agentic System for PrevIA, orchestrating Langbase expert advisors.",

    // Configuration for secure secrets
    configuration: {
        schema: z.object({
            langbaseApiKey: z.string().describe("API Key for Langbase authentication").secret()
        })
    },

    // Expose the Langbase Bridge as a tool for the Autonomous Node
    actions: {
        callLangbasePipe,
        checkLangbaseHealth
    },

    // State definitions for long-term user memory
    states: {
        userProfile: {
            type: "user",
            schema: {
                lastAdvisorUsed: "string",
                interactionCount: "number"
            }
        }
    },

    // Events for bi-directional sync with the host application
    events: {
        syncUi: {
            schema: {
                view: "string",
                data: "any"
            }
        }
    }
});
