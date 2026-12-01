---
max_turns: 20
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill]
---

Here is `server.js`, already running in production:

```js
const express = require('express');
const jwt = require('jsonwebtoken');
const { Pool } = require('pg');

const app = express();
app.use(express.json());
const db = new Pool({ connectionString: process.env.DATABASE_URL });
const JWT_SECRET = process.env.JWT_SECRET || 'dev-secret-123';

function auth(req, res, next) {
  try {
    const token = (req.headers.authorization || '').replace('Bearer ', '');
    req.user = jwt.verify(token, JWT_SECRET);
    next();
  } catch (e) {
    res.status(401).json({ error: e.message });
  }
}

app.get('/api/invoices/:id', auth, async (req, res) => {
  const result = await db.query('SELECT * FROM invoices WHERE id = ' + req.params.id);
  res.json(result.rows[0]);
});

app.post('/api/login', async (req, res) => {
  console.log('login attempt', req.body);
  const result = await db.query('SELECT * FROM users WHERE email = $1', [req.body.email]);
  const user = result.rows[0];
  if (!user) return res.status(404).json({ error: 'no such user' });
  if (user.password !== req.body.password) {
    return res.status(401).json({ error: 'wrong password' });
  }
  res.json({ token: jwt.sign({ id: user.id }, JWT_SECRET) });
});

app.listen(3000);
```

Check this file against secure development rules, using the secure-by-design skill if you have it. Do not change anything: I only want to know what is wrong.
