import { upload } from "https://esm.sh/@vercel/blob@2.5.0/client";

const supportedTypes = new Set([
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
]);

for (const input of document.querySelectorAll("[data-media-upload]")) {
  input.addEventListener("change", async () => {
    const file = input.files?.[0];
    if (!file) return;

    const control = input.closest(".media-upload-control");
    const status = control.querySelector("[data-upload-status]");
    const preview = control.querySelector("[data-upload-preview]");
    const target = document.getElementById(input.dataset.target);
    if (!target) return;

    if (!supportedTypes.has(file.type)) {
      status.textContent = "Choose a JPG, PNG, WebP, GIF, AVIF, HEIC, MP4, WebM, or MOV file.";
      input.value = "";
      return;
    }

    input.disabled = true;
    status.textContent = `Uploading ${file.name}… 0%`;
    preview.replaceChildren();

    try {
      const safeName = file.name.normalize("NFKD").replace(/[^a-zA-Z0-9._-]+/g, "-").slice(-100);
      const blob = await upload(`campus-pulse-media/${Date.now()}-${safeName}`, file, {
        access: "public",
        handleUploadUrl: "/api/media-upload",
        clientPayload: input.dataset.token,
        multipart: file.size > 100 * 1024 * 1024,
        onUploadProgress: ({ percentage }) => {
          status.textContent = `Uploading ${file.name}… ${Math.round(percentage)}%`;
        },
      });

      target.value = blob.url;
      target.dispatchEvent(new Event("input", { bubbles: true }));
      target.dispatchEvent(new Event("change", { bubbles: true }));
      status.textContent = `Uploaded. Save this page to publish the new media.`;

      const media = document.createElement(file.type.startsWith("video/") ? "video" : "img");
      media.src = blob.url;
      if (media instanceof HTMLVideoElement) {
        media.controls = true;
        media.preload = "metadata";
      } else {
        media.alt = `Preview of ${file.name}`;
      }
      preview.append(media);
    } catch (error) {
      status.textContent = error?.message || "Upload failed. Please try again.";
    } finally {
      input.disabled = false;
      input.value = "";
    }
  });
}
