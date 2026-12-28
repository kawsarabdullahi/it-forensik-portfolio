const router = require("express").Router();
const db = require("../models");
const productServices = require("../services/productServices");
const bcrypt = require("bcrypt");
const { requireAuth, requireAdmin, requireSelfOrAdmin } = require("../middleware/authMiddleware");

// Fält som en användare själv får ändra. Roll och id kan aldrig sättas via
// anropet, vilket förhindrar att någon gör sig själv till admin.
const EDITABLE_FIELDS = ["email", "f_name", "l_name"];
function pick(obj, fields) {
  return Object.fromEntries(fields.filter((f) => obj[f] !== undefined).map((f) => [f, obj[f]]));
}

const constraints = {
  email: {
    length: {
      minimum: 4,
      maximum: 200,
      tooShort: "^E-postadressen måste vara minst %{count} tecken lång.",
      tooLong: "^E-postadressen får inte vara längre än %{count} tecken lång.",
    },
    email: {
      message: "^E-postadressen är i ett felaktigt format.",
    },
  },
  f_name: {
    length: {
      minimum: 2,
      maximum: 50,
      tooShort: "^Förnamnet måste vara minst %{count} tecken lång.",
      tooLong: "^Användarnamnet får inte vara längre än %{count} tecken lång.",
    },
  },
  l_name: {
    length: {
      minimum: 2,
      maximum: 150,
      tooShort: "^Användarnamnet måste vara minst %{count} tecken lång.",
      tooLong: "^Användarnamnet får inte vara längre än %{count} tecken lång.",
    },
  },
};

// Hämta alla användare
router.get("/", requireAdmin, (req, res) => {
  productServices.getAllUsers().then((result) => {
    res.status(result.status).json(result.data);
  });
});

// Hämta kundvagnar för en användare
router.get("/:id/carts", requireSelfOrAdmin, (req, res) => {
  const id = req.params.id;
  productServices.getByUser(id).then((result) => {
    res.status(result.status).json(result.data);
  });
});

router.get("/:id/reviews", requireAuth, (req, res) => {
  const id = req.params.id;
  productServices.getReviewByUser(id).then((result) => {
    res.status(result.status).json(result.data);
  });
});

router.get("/:id/review", requireAuth, (req, res) => {
  const id = req.params.id;
  productServices.getReviewById(id).then((result) => {
    res.status(result.status).json(result.data);
  });
});

// Hämta användare med ID
router.get("/:id", requireSelfOrAdmin, (req, res) => {
  const id = req.params.id;
  productServices.getByUserID(id).then((result) => {
    res.status(result.status).json(result.data);
  });
});

// Skapa ny användare (endast admin). Vanliga användare registrerar sig via
// /auth/register. Lösenord krävs och hashas, inget standardlösenord används.
router.post("/", requireAdmin, async (req, res) => {
  const { password, role } = req.body;
  if (!password || password.length < 12) {
    return res.status(400).json({ error: "Lösenord på minst 12 tecken krävs" });
  }
  try {
    const result = await db.user.create({
      ...pick(req.body, EDITABLE_FIELDS),
      password: await bcrypt.hash(password, 12),
      role: role === "admin" ? "admin" : "customer",
    });
    const { password: _, ...userWithoutPassword } = result.toJSON();
    res.status(201).json(userWithoutPassword);
  } catch (err) {
    res.status(400).json({ error: "Kunde inte skapa användaren" });
  }
});

router.put("/:id", requireSelfOrAdmin, (req, res) => {
  const id = req.params.id;
  const user = pick(req.body, EDITABLE_FIELDS);
  productServices.updateUser(id, user).then((result) => {
    res.status(result.status).json(result.data);
  });
});

router.put("/:id/review", requireAdmin, (req, res) => {
  const id = req.params.id;
  const review = req.body
  productServices.updateReview(id, review).then((result) => {
    res.status(result.status).json(result.data);
  });
});

router.delete("/:id/destroyReview", requireAdmin, (req, res) => {
  const id = req.params.id;
  productServices.destroyReview(id).then((result) => {
    res.status(result.status).json(result.data);
  })
});

router.delete("/:id", requireAdmin, (req, res) => {
  const id = req.params.id;
  productServices.destroyUser(id).then((result) => {
    res.status(result.status).json(result.data);
  });
});

module.exports = router;
