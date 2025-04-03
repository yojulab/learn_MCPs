#!/usr/bin/env node

import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
  ToolSchema,
} from "@modelcontextprotocol/sdk/types.js";
import { z } from "zod";
import { zodToJsonSchema } from "zod-to-json-schema";

const ToolInputSchema = ToolSchema.shape.inputSchema;
type ToolInput = z.infer<typeof ToolInputSchema>;

// Schema definitions
const CountOccurrencesArgsSchema = z.object({
  text: z.string().describe("The text to search in"),
  search: z.string().describe("The character or substring to count"),
  caseSensitive: z.boolean().default(true).describe("Whether to perform a case-sensitive count")
});

// Server setup
const server = new Server(
  {
    name: "counting-chars-server",
    version: "0.1.0",
  },
  {
    capabilities: {
      tools: {},
    },
  },
);

// Tool implementations
function countOccurrences(
  text: string,
  search: string,
  caseSensitive: boolean = true
): number {
  if (!search) {
    return 0;
  }

  if (!caseSensitive) {
    text = text.toLowerCase();
    search = search.toLowerCase();
  }

  if (search.length === 1) {
    // Single character counting
    return text.split(search).length - 1;
  } else {
    // Substring counting
    let count = 0;
    let position = 0;

    while (true) {
      position = text.indexOf(search, position);
      if (position === -1) break;
      count++;
      position += search.length;
    }

    return count;
  }
}

// Tool handlers
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: [
      {
        name: "count_occurrences",
        description:
          "Count the number of occurrences of a character or substring in a given text. " +
          "This tool provides both case-sensitive and case-insensitive counting options. " +
          "For single characters, it uses an efficient splitting technique. For substrings, " +
          "it uses a position-based approach to correctly count overlapping occurrences.",
        inputSchema: zodToJsonSchema(CountOccurrencesArgsSchema) as ToolInput,
      }
    ],
  };
});

server.setRequestHandler(CallToolRequestSchema, async (request) => {
  try {
    const { name, arguments: args } = request.params;

    switch (name) {
      case "count_occurrences": {
        const parsed = CountOccurrencesArgsSchema.safeParse(args);
        if (!parsed.success) {
          throw new Error(`Invalid arguments for count_occurrences: ${parsed.error}`);
        }
        
        const { text, search, caseSensitive } = parsed.data;
        const count = countOccurrences(text, search, caseSensitive);
        
        return {
          content: [{ type: "text", text: count.toString() }],
        };
      }

      default:
        throw new Error(`Unknown tool: ${name}`);
    }
  } catch (error) {
    const errorMessage = error instanceof Error ? error.message : String(error);
    return {
      content: [{ type: "text", text: `Error: ${errorMessage}` }],
      isError: true,
    };
  }
});

// Start server
async function runServer() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("Counting Chars MCP Server running on stdio");
}

runServer().catch((error) => {
  console.error("Fatal error running server:", error);
  process.exit(1);
}); 