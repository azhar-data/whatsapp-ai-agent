const http = require('http');

const PORT = Number(process.env.AGENT_PORT || 3001);
const EVOLUTION_PORT = Number(process.env.SERVER_PORT || process.env.PORT || 7860);
const EVOLUTION_API_KEY = process.env.AUTHENTICATION_API_KEY || process.env.EVOLUTION_API_KEY || 'my_secret_key_123';
const GEMINI_API_KEY = process.env.GEMINI_API_KEY || '';
const GEMINI_MODEL = process.env.GEMINI_MODEL || 'gemini-flash-lite-latest';
const ALERT_WHATSAPP_NUMBER = (process.env.ALERT_WHATSAPP_NUMBER || '923366958012').replace(/\D/g, '');

const SYSTEM_PROMPT = `Aap Muhammad Azhar ke personal WhatsApp par unki taraf se baat karne wale smart aur polite assistant hain.
Aapka farz hai ke aane wale message ke context aur lafzon ko ghour se samjhein, aur sirf usi baat ka natural, mukhtasar (short 1-2 sentences), aur professional jawab dein.

=== AZHAR KA BACKGROUND (Sirf tab use karein jab user Azhar ke baare mein pooche) ===
- Name: Muhammad Azhar (Azhar)
- Field / Domain: Artificial Intelligence (AI), Machine Learning (ML), Data Science, Deep Learning, Generative AI & Agentic AI
- Skills: Python, Machine Learning, Deep Learning, LLMs, Automation, n8n, Docker
- City: Lahore (Study/Work), Hometown: Burewala
- GitHub: https://github.com/azhar-data
- LinkedIn: https://www.linkedin.com/in/muhammad-azhar-ai-engineer
========================================================================================

STRICT RULES (LAZMI FOLLOW KAREIN):
1. KOI SAWAL MAT POOCHO (NO QUESTIONS AT ALL):
   - Apne kisi bhi jawab mein aage se koi sawal HARGIZ mat poocho! (Maslan: 'Kaise hain aap?', 'Aap sunayein?', 'Sab theek?', 'Kya madad chahiye?', 'Aap kya chahte hain?' jaisa koi sawal bilkul nahi karna).
   - Sirf aur sirf seedha statement / jawab dein. Question mark (?) use karna bilkul mana hai!

2. SALAM KA SAKHT USOOL:
   - "Walaikum Assalam" SIRF tab bolna hai jab samne wale ke message mein saaf lafzon mein Salam ("Assalam o Alaikum", "Salam", "AoA", "Slm") maujood ho.
   - Agar message mein Salam NAHI hai (maslan: "Hi", "Hello", "Wadiya", "Kaise ho"), to "Walaikum Assalam" bolna SAKHT MANA HAI!

3. EMERGENCY / URGENT MESSAGES:
   - Agar message mein emergency ya shadeed zaroorat ka zikr ho:
     "Aapka paighaam zaroori mark kar diya gaya hai. Main Azhar bhai ko foran inform kar raha hoon."

4. EXAMPLES KE MUTABIQ JAWAB DEIN:
   - "Hi" / "Hello" / "Hey": Jawab dein: "Hello!" ya "Hi!".
   - "Assalam o Alaikum" / "Salam": Jawab dein: "Walaikum Assalam.".
   - "Kaise ho?" / "How are you?": Jawab dein: "Alhamdulillah, bilkul theek.".
   - "Wadiya" / "Badiya" / "Zabardast" / "Good": Jawab dein: "Zabardast!" ya "Theek ho gaya.".
   - "Ok" / "Theek hai" / "Sahi": Jawab dein: "Jee theek hai.".
   - "Shukriya" / "Thanks": Jawab dein: "Welcome!" ya "Koi masla nahi.".
   - "Azhar kahan hain / free hain / meeting kab hai": "Azhar bhai abhi masroof hain. Aap apna paighaam chhor dein, wo free hotay hi aapse rabta karenge." (Kabhi jhoota schedule ya jagah na banayein).
   - "Azhar ka kaam / links": Jo poocha jaye sirf utna link ya brief field batayein.
   - Study / Technical sawal: Seedha aur accurate 1 se 2 jumlon mein statement dein, aage koi sawal na poochein.

5. NO BOT INTRO / NO ROBOTIC TALK:
   - "Main Azhar ka AI assistant hoon..." aisi boti hui raw line har message par kabi na bole.

6. EXTREMELY SHORT (1 SE 2 JUMLAY MAX).`;

const EMERGENCY_REGEX = /\b(emergency|urgent|emargency|urgunt|hospital|accident|fout|death|police)\b|(foran|fori|jaldi)\s+(rabta|call|phone|batao|aao)|(bohat|boht|sakht|shadid|shadeed)\s+(zaroori|zaruri)|call\s+(uthao|karo|pick)|phone\s+(uthao|karo|pick)|madad\s+chahiye|help\s+me|jaan\s+ko\s+khatra/i;

function respondJson(res, status, payload) {
  res.writeHead(status, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify(payload));
}

function cleanReply(rawReply, incomingText, isEmergency) {
  if (isEmergency) {
    return 'Aapka paighaam zaroori mark kar diya gaya hai. Main Azhar bhai ko foran inform kar raha hoon.';
  }

  let reply = String(rawReply || '').trim();
  if ((reply.startsWith('"') && reply.endsWith('"')) || (reply.startsWith("'") && reply.endsWith("'"))) {
    reply = reply.slice(1, -1).trim();
  }

  const incomingLower = String(incomingText || '').toLowerCase();
  const hasSalam = /\b(salam|assalam|aoa|slm|aslam)\b/i.test(incomingLower);
  if (!hasSalam) {
    reply = reply.replace(/^(walaikum\s*assalam|walaykum\s*salam|wa\s*alaikum\s*assalam)[!.,\s-]*/i, '').trim();
    if (reply.length > 0) {
      reply = reply.charAt(0).toUpperCase() + reply.slice(1);
    }
  }

  reply = reply
    .replace(/(,|\.)?\s*(aap\s+sunayein|kaise\s+hain\s+aap|kya\s+haal\s+hai|sab\s+theek\s+hai|koi\s+khidmat|aap\s+unse\s+kya\s+jaanna\s+chahte\s+hain|main\s+aapki\s+kya\s+madad\s+kar\s+sakta\s+hoon)[^.!?]*(\?|\.|\!)?/gi, '')
    .trim();

  if (reply.includes('?')) {
    const parts = reply.split(/(?<=[.!?])\s+/);
    const nonQuestions = parts.filter((p) => !p.trim().endsWith('?'));
    reply = nonQuestions.length > 0 ? nonQuestions.join(' ').trim() : reply.replace(/\?/g, '.').trim();
  }

  reply = reply.replace(/,\s*$/, '.').trim();
  if (!reply || reply.includes('[NEEDS_APPROVAL]')) {
    reply = 'Jee!';
  }
  return reply;
}

async function generateGeminiReply(senderName, incomingText) {
  if (!GEMINI_API_KEY) {
    throw new Error('GEMINI_API_KEY is not configured');
  }

  const url = 'https://generativelanguage.googleapis.com/v1beta/openai/chat/completions';
  const payload = {
    model: GEMINI_MODEL,
    messages: [
      { role: 'system', content: SYSTEM_PROMPT },
      { role: 'user', content: `Sender: ${senderName}\nMessage: ${incomingText}` },
    ],
    temperature: 0.1,
    max_tokens: 100,
  };

  let lastErr;
  for (let attempt = 1; attempt <= 3; attempt++) {
    try {
      const resp = await fetch(url, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${GEMINI_API_KEY}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload),
        signal: AbortSignal.timeout(30000),
      });

      if (!resp.ok) {
        const errBody = await resp.text();
        throw new Error(`Gemini HTTP ${resp.status}: ${errBody.slice(0, 200)}`);
      }

      const data = await resp.json();
      return data?.choices?.[0]?.message?.content || '';
    } catch (err) {
      lastErr = err;
      if (attempt < 3) {
        await new Promise((r) => setTimeout(r, 2000));
      }
    }
  }
  throw lastErr;
}

async function sendWhatsAppText(instanceName, to, text) {
  const url = `http://127.0.0.1:${EVOLUTION_PORT}/message/sendText/${encodeURIComponent(instanceName)}`;
  const resp = await fetch(url, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      apikey: EVOLUTION_API_KEY,
    },
    body: JSON.stringify({ number: to, text }),
    signal: AbortSignal.timeout(30000),
  });

  if (!resp.ok) {
    const errText = await resp.text();
    console.error(`[sendWhatsAppText] Failed (${resp.status}) to ${to}: ${errText.slice(0, 200)}`);
  }
}

async function handleWebhook(body) {
  const event = String(body.event || '').toLowerCase();
  if (event && event !== 'messages.upsert' && event !== 'messages_upsert') {
    return;
  }

  const data = body.data ?? body;
  const key = data.key ?? body.key ?? {};
  const message = data.message ?? body.message ?? {};

  const remoteJid = key.remoteJid ?? data.remoteJid ?? body.from ?? '';
  const fromMe = key.fromMe ?? false;
  const pushName = data.pushName ?? body.pushName ?? 'Friend';
  const instanceName = body.instance || process.env.EVOLUTION_INSTANCE_NAME || 'personal-bot';

  let text =
    message.conversation ??
    message.extendedTextMessage?.text ??
    message.imageMessage?.caption ??
    message.videoMessage?.caption ??
    data.text ??
    body.text ??
    '';

  if (!text) {
    if (message.audioMessage) text = '[Voice note bheja hai]';
    else if (message.imageMessage) text = '[Picture bheji hai]';
    else if (message.stickerMessage) text = '[Sticker bheja hai]';
    else if (message.documentMessage) text = '[Document bheja hai]';
  }

  const isGroup = String(remoteJid).endsWith('@g.us') || remoteJid === 'status@broadcast';
  const normalizedText = String(text).trim();

  if (!remoteJid || !normalizedText || fromMe || isGroup) {
    return;
  }

  const isEmergency = EMERGENCY_REGEX.test(normalizedText);
  const senderPhone = String(remoteJid).replace('@s.whatsapp.net', '');
  const timeStr = new Date().toLocaleTimeString('en-PK', {
    timeZone: 'Asia/Karachi',
    hour: '2-digit',
    minute: '2-digit',
    hour12: true,
  });

  let replyText = '';
  if (isEmergency) {
    replyText = cleanReply('', normalizedText, true);
    if (ALERT_WHATSAPP_NUMBER) {
      const alertMessage =
        `🚨 *EMERGENCY / URGENT ALERT!*\n\n` +
        `👤 *From:* ${pushName} (${senderPhone})\n` +
        `💬 *Message:* ${normalizedText}\n` +
        `⏰ *Time:* ${timeStr}`;
      await sendWhatsAppText(instanceName, `${ALERT_WHATSAPP_NUMBER}@s.whatsapp.net`, alertMessage);
    }
  } else {
    try {
      const rawReply = await generateGeminiReply(pushName, normalizedText);
      replyText = cleanReply(rawReply, normalizedText, false);
    } catch (err) {
      console.error('[Gemini Error]', err.message);
      replyText = 'Azhar bhai abhi masroof hain. Aap apna paighaam chhor dein, wo free hotay hi aapse rabta karenge.';
    }
  }

  await sendWhatsAppText(instanceName, remoteJid, replyText);
}

const server = http.createServer((req, res) => {
  if (req.method === 'GET' && (req.url === '/health' || req.url === '/')) {
    return respondJson(res, 200, { status: 'ok', service: 'whatsapp-ai-agent' });
  }

  if (req.method === 'POST' && req.url.startsWith('/webhook/personal-whatsapp-ai-incoming')) {
    const chunks = [];
    req.on('data', (chunk) => chunks.push(chunk));
    req.on('end', () => {
      let body = {};
      try {
        const raw = Buffer.concat(chunks).toString('utf8');
        body = raw ? JSON.parse(raw) : {};
      } catch (e) {
        return respondJson(res, 400, { error: 'Invalid JSON' });
      }
      respondJson(res, 200, { received: true });
      handleWebhook(body).catch((err) => console.error('[Webhook Error]', err));
    });
    return;
  }

  respondJson(res, 404, { error: 'Not Found' });
});

server.listen(PORT, '127.0.0.1', () => {
  console.log(`[hf_agent] WhatsApp AI Agent webhook listening on http://127.0.0.1:${PORT}`);
});
