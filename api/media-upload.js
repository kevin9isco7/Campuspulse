const crypto = require("node:crypto");
const { handleUpload } = require("@vercel/blob/client");

const ALLOWED_TYPES = [
  "image/jpeg",
  "image/png",
  "image/webp",
  "image/gif",
  "image/avif",
  "image/heic",
  "video/mp4",
  "video/webm",
  "video/quicktime",
  "video/x-m4v",
];
const MAX_UPLOAD_SIZE_BYTES = 250 * 1024 * 1024;

function isValidAdminToken(token) {
  if (!process.env.MEDIA_UPLOAD_SIGNING_KEY || typeof token !== "string") return false;
  const [userId, expires, signature, extra] = token.split(".");
  if (!userId || !expires || !signature || extra !== undefined) return false;
  if (!/^\d+$/.test(userId) || !/^\d+$/.test(expires)) return false;
  if (Number(expires) < Math.floor(Date.now() / 1000)) return false;
  const expected = crypto
    .createHmac("sha256", process.env.MEDIA_UPLOAD_SIGNING_KEY)
    .update(`${userId}:${expires}`)
    .digest("hex");
  const suppliedBuffer = Buffer.from(signature, "hex");
  const expectedBuffer = Buffer.from(expected, "hex");
  return suppliedBuffer.length === expectedBuffer.length && crypto.timingSafeEqual(suppliedBuffer, expectedBuffer);
}

module.exports = async function handler(req, res) {
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    return res.status(405).json({ error: "Method not allowed" });
  }
  if (!process.env.BLOB_READ_WRITE_TOKEN) {
    return res.status(503).json({ error: "Media storage is not connected." });
  }

  try {
    const result = await handleUpload({
      token: process.env.BLOB_READ_WRITE_TOKEN,
      body: req.body,
      request: req,
      onBeforeGenerateToken: async (pathname, clientPayload) => {
        if (!isValidAdminToken(clientPayload)) throw new Error("Your dashboard upload session expired. Refresh the page and try again.");
        if (!pathname.startsWith("campus-pulse-media/")) throw new Error("Upload path is not allowed.");
        return {
          access: "public",
          addRandomSuffix: true,
          allowedContentTypes: ALLOWED_TYPES,
          maximumSizeInBytes: MAX_UPLOAD_SIZE_BYTES,
        };
      },
    });
    return res.status(200).json(result);
  } catch (error) {
    console.warn("Campus Pulse media upload was rejected.", error?.message || "Unknown upload error");
    return res.status(400).json({ error: "Upload could not be authorized. Check the file type and size, then try again." });
  }
};
