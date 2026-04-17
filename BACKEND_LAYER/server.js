const express = require("express");

const cors = require("cors");

const dotenv = require("dotenv");

dotenv.config();

const app = express();

app.use(cors());

app.use(express.json());

const PORT = process.env.BACKEND_PORT || 5000;

const AI_LAYER_URL = process.env.AI_LAYER_URL || "http://localhost:8000";

app.get("/", (req, res) => {

  res.json({

    status: "success",

    message: "Backend layer is running"

  });

});

app.post("/api/chat", async (req, res) => {

  try {

    const { message, history = [] } = req.body;

    if (!message || !message.trim()) {

      return res.status(400).json({

        status: "error",

        message: "Message is required"

      });

    }

    const response = await fetch(`${AI_LAYER_URL}/chat`, {

      method: "POST",

      headers: {

        "Content-Type": "application/json"

      },

      body: JSON.stringify({

        message,

        history

      })

    });

    if (!response.ok) {

      const errorData = await response.json();

      return res.status(response.status).json({

        status: "error",

        message: errorData.detail || "AI layer request failed"

      });

    }

const data = await response.json();

    return res.json({

      status: "success",

      data: {

        reply: data.reply

      }

    });

  } catch (error) {

    return res.status(500).json({

      status: "error",

      message: error.message || "Internal server error"

    });

  }

});

app.listen(PORT, () => {

  console.log(`Backend server running on http://localhost:${PORT}`);

});