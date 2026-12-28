const db = require("../models");
const bcrypt = require("bcrypt");
const {
  createResponseSuccess,
  createResponseError,
  createResponseMessage,
} = require("../helpers/responseHelper");
const seedDatabase = require("../seeders/dbSeed");
const { createToken } = require("../middleware/authMiddleware");

async function login(credentials) {
  try {
    
    
    if (!credentials.email || !credentials.password) {
      console.log("Email eller lösenord saknas");
      return createResponseError(400, "Email and password are required");
    }

    const user = await db.user.findOne({ where: { email: credentials.email } });
    
    if (!user) {
      
      return createResponseError(401, "Invalid email or password");
    }
    
    
    
    // Konton utan giltig bcrypt-hash får inte logga in. Tidigare sparades
    // då det inskrivna lösenordet som nytt, vilket gav vem som helst åtkomst.
    if (!user.password || (!user.password.startsWith('$2b$') && !user.password.startsWith('$2a$'))) {
      return createResponseError(401, "Invalid email or password");
    }

    // Jämför lösenord
    console.log("Jämför lösenord med bcrypt");
    const passwordMatch = await bcrypt.compare(credentials.password, user.password);
    
    if (!passwordMatch) {
      console.log("Lösenord matchar inte");
      return createResponseError(401, "Invalid email or password");
    }

    // Om lösenordet stämde, skapa användarobjekt att skicka tillbaka
    const userDetails = {
      id: user.id,
      email: user.email,
      f_name: user.f_name,
      l_name: user.l_name,
      role: user.role || 'customer'
    };

    console.log("Inloggning lyckades");
    return createResponseSuccess({ ...userDetails, token: createToken(userDetails) });
  } catch (error) {
    console.error("Login error:", error);
    return createResponseError(error.status || 500, error.message);
  }
}

async function register(userData) {
  try {
    if (!userData.email || !userData.password || !userData.f_name || !userData.l_name) {
      return createResponseError(400, "Email, password, first name, and last name are required");
    }

    const existingUser = await db.user.findOne({ where: { email: userData.email } });
    if (existingUser) {
      return createResponseError(409, "A user with this email already exists");
    }

    const hashedPassword = await bcrypt.hash(userData.password, 10);
    
    const newUser = await db.user.create({
      email: userData.email,
      password: hashedPassword,
      f_name: userData.f_name,
      l_name: userData.l_name,
      role: 'customer'
    });

    const userDetails = {
      id: newUser.id,
      email: newUser.email,
      f_name: newUser.f_name,
      l_name: newUser.l_name,
      role: newUser.role
    };

    return createResponseSuccess(userDetails);
  } catch (error) {
    return createResponseError(error.status || 500, error.message);
  }
}

// Återställ databas
async function resetDatabase() {
  try {
    await seedDatabase(true);
    return createResponseMessage(200, "Database reset successfully");
  } catch (error) {
    return createResponseError(500, "Failed to reset database: " + error.message);
  }
}

// Skapar ett administratörskonto vid start endast om ADMIN_EMAIL och
// ADMIN_PASSWORD är satta i miljön. Inga standardlösenord finns i koden,
// och befintliga lösenord skrivs aldrig över.
async function ensureAdminAccount() {
  const email = process.env.ADMIN_EMAIL;
  const password = process.env.ADMIN_PASSWORD;
  if (!email || !password) {
    console.log("ADMIN_EMAIL/ADMIN_PASSWORD saknas: inget administratörskonto skapas");
    return false;
  }
  if (password.length < 12) {
    console.error("ADMIN_PASSWORD måste vara minst 12 tecken: inget konto skapas");
    return false;
  }
  try {
    const [, created] = await db.user.findOrCreate({
      where: { email },
      defaults: {
        f_name: "Admin",
        l_name: "User",
        password: await bcrypt.hash(password, 12),
        role: "admin",
      },
    });
    console.log(created ? "Administratörskonto skapat" : "Administratörskonto finns redan");
    return true;
  } catch (error) {
    console.error("Kunde inte skapa administratörskonto:", error.message);
    return false;
  }
}

module.exports = {
  login,
  register,
  resetDatabase,
  ensureAdminAccount  // Export the new function
};
