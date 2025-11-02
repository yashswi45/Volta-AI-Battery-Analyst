const express = require('express');
const cors = require('cors');
const axios = require('axios'); // Used to call our Python API

// 1. Setup the Express App
const app = express();
app.use(cors()); // Enable CORS for all routes
app.use(express.json()); // Enable parsing of JSON request bodies

// 2. Define the Flask API endpoint
// This is the address of the Python API you have running
const FLASK_API_URL = 'http://127.0.0.1:5000/predict';

// 3. Define our new API endpoint for the React frontend
// The React app will call this endpoint
app.post('/api/get-prediction', async (req, res) => {
    try {
        // Get the 'sequence' data sent from the React frontend
        const { sequence } = req.body;

        if (!sequence) {
            return res.status(400).json({ error: 'No sequence data provided' });
        }

        // 4. Call the Flask API
        // We forward the sequence data to the Python API
        console.log('Forwarding request to Flask API...');
        const flaskResponse = await axios.post(FLASK_API_URL, {
            sequence: sequence
        });

        // 5. Send the prediction back to the React frontend
        console.log('Prediction received from Flask, sending to frontend.');
        res.json(flaskResponse.data);

    } catch (error) {
        console.error('Error calling Flask API:', error.message);
        res.status(500).json({ error: 'Error communicating with the AI service' });
    }
});

// 6. Start the Node.js server
const PORT = 3001; // We run on port 3001 (React usually runs on 3000)
app.listen(PORT, () => {
    console.log(`Node.js server running on http://127.0.0.1:${PORT}`);
    console.log(`Ready to proxy requests to Flask API at ${FLASK_API_URL}`);
});
