// frontend-node/index.js

const express = require('express');
const axios = require('axios');
const path = require('path');
const app = express();
const PORT = 3000;

app.use(express.urlencoded({ extended: true }));
app.use(express.json());
app.use(express.static('public'));

app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'index.html'));
});

app.post('/submit', async (req, res) => {
  const { lang, category, land } = req.body;

  try {
    const response = await axios.post('http://localhost:5000/recommend', {
      lang,
      category,
      land
    });
    res.json(response.data);
  } catch (err) {
    res.status(500).send('Backend Error: ' + err.message);
  }
});

app.listen(PORT, () => {
  console.log(`Frontend running at http://localhost:${PORT}`);
});
