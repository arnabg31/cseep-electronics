এই ফোল্ডারে আপনার নিজের ছবি (JPG/PNG/WEBP) বা ছোট ভিডিও ক্লিপ (MP4/MOV/WEBM) রাখুন।
ভিডিও তৈরির সময় টুল এগুলো বিষয় অনুযায়ী দৃশ্যে বসিয়ে দেবে (ইলাস্ট্রেশনের জায়গায়, ফ্রেমের ভেতরে)।

ফাইলের নাম তিনভাবে দেওয়া যায়:

১) বিষয়ের নাম দিয়ে — ওই বিষয়ের সব দৃশ্যে বসবে (সবচেয়ে সহজ):
     printer.mp4   phone.jpg   fire.mp4   erp.png   firstaid.jpg   ppe.jpg   ...
   বিষয়ের নামগুলো illustrations ফোল্ডারের ছবির নামের মতোই
   (agent, phone, erp, printer, components, industry, career, checklist, question, escalation,
    clock, handshake, warning, fire, firstaid, ppe, electric, recycle, heart, exit, lifting, resume,
    digital, team, eco, justice, speech, feedback, logbook, office, repair, privacy, trainer, puzzle)

২) নির্দিষ্ট একটি দৃশ্যের জন্য:  video_c2_3_s4.jpg
     = ভিডিও video_c2_3.mp4-এর ৪ নম্বর দৃশ্য।
     দৃশ্যের নম্বর জানতে "Windows - Preview video (no voice).bat" চালিয়ে দেখুন, অথবা
     "Video Script (for reading).docx" ফাইলে "স্লাইড ১, ২, ৩..." গুনে নিন।

৩) video_scripts.json-এ কোনো দৃশ্যে  "media": "myclip.mp4"  লিখে।

অগ্রাধিকার: (২) নির্দিষ্ট দৃশ্য → (৩) json → (১) বিষয়ের নাম। কোনো মিল না থাকলে আগের মতো ইলাস্ট্রেশন দেখাবে।

টিপস:
 • ছবি অনুভূমিক (৪:৩ বা ১৬:৯) হলে সবচেয়ে ভালো দেখায়; ফ্রেমের মাপে মাঝখান থেকে কেটে বসানো হয়।
 • স্থির ছবি দৃশ্যের পুরো সময় ধরে ধীরে সরে (Ken Burns)। ভিডিও ক্লিপ ছোট হলে বারবার চলে (loop)।
 • ক্লিপের নিজের শব্দ বাদ যায় — শুধু শিক্ষকের কণ্ঠ শোনা যায়।
 • ৫–১৫ সেকেন্ডের ছোট ক্লিপই যথেষ্ট; বড় ফাইল দিলে ভিডিও তৈরিতে সময় বেশি লাগবে।
 • শুধু নিজের তোলা বা ব্যবহারের অনুমতি আছে এমন ছবি/ভিডিও দিন।
 • নতুন ছবি দিলে বা বদলালে আবার "Make all videos" চালান — শুধু সংশ্লিষ্ট ভিডিওগুলো নতুন হবে।
