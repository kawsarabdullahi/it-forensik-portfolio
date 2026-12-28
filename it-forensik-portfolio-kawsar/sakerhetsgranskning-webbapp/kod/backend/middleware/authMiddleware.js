const jwt = require("jsonwebtoken");

// Hemligheten för att signera tokens läses från miljön. Servern vägrar
// starta utan den, så att ingen kör med en svag standardnyckel.
const JWT_SECRET = process.env.JWT_SECRET;
if (!JWT_SECRET || JWT_SECRET.length < 32) {
  throw new Error("JWT_SECRET saknas eller är kortare än 32 tecken (se .env.example)");
}

// Läser och verifierar en signerad token från headern Authorization.
// Klienten kan inte längre själv ange vem den är (tidigare X-User-Info).
function extractUser(req, res, next) {
  req.user = null;
  const header = req.headers.authorization || "";
  if (header.startsWith("Bearer ")) {
    try {
      const payload = jwt.verify(header.slice(7), JWT_SECRET, { algorithms: ["HS256"] });
      req.user = { id: payload.sub, role: payload.role };
    } catch (error) {
      req.user = null; // ogiltig eller utgången token behandlas som utloggad
    }
  }
  next();
}

// Kräver inloggning: 401 om ingen giltig token finns.
function requireAuth(req, res, next) {
  if (!req.user) {
    return res.status(401).json({ error: "Inloggning krävs" });
  }
  next();
}

// Kräver administratörsroll: 403 för inloggade som inte är admin.
function requireAdmin(req, res, next) {
  if (!req.user) {
    return res.status(401).json({ error: "Inloggning krävs" });
  }
  if (req.user.role !== "admin") {
    return res.status(403).json({ error: "Endast administratörer" });
  }
  next();
}

// Kräver att användaren är admin eller själv äger resursen (/:id).
function requireSelfOrAdmin(req, res, next) {
  if (!req.user) {
    return res.status(401).json({ error: "Inloggning krävs" });
  }
  if (req.user.role !== "admin" && String(req.user.id) !== String(req.params.id)) {
    return res.status(403).json({ error: "Ej behörig" });
  }
  next();
}

function createToken(user) {
  return jwt.sign({ sub: user.id, role: user.role }, JWT_SECRET, {
    algorithm: "HS256",
    expiresIn: "2h",
  });
}

module.exports = {
  extractUser,
  requireAuth,
  requireAdmin,
  requireSelfOrAdmin,
  createToken,
};
