# Ketchup as a video

Follow the skill `ketchup`, but show what occurred as a short video with subtitles, in place of the summary and the pictures. The render of the video, outside the repository, is the one exception to the read-only rule. The reply is the first sentence of the skill, the video, one line with the work that remains and that you can do, and the action items. When the video shows the options of a decision, call each option by its name in the video. If the render fails, or the machine has no tool that makes a video (`command -v ffmpeg`), say so in one line and give the action items.

## Slides

Use the screenshots, recordings, diffs and data that the work made, not the text of the conversation about them. Before you draw, write the one sentence that the owner must keep and one line for each slide. Remove each slide that does not change what the owner knows. Use at most 10 slides. These notes do not go into the reply.

Each slide makes one point. Build the slides on one picture and change it from slide to slide. A color or a shape has the same meaning on each slide. Show the work as pictures: how a system works, a chain of tasks with the state of each, a before and after, options side by side. Point at the change with arrows, highlights and motion. A slide is never a list, a table, or boxes with no connection.

Keep the text to a minimum. Put each label on the thing that it names, in plain words. Never write a caption for what the picture shows, and never give a fact two times.

Show the result of each thing that the owner asked for, and if it is done, still in work, failed or not checked. Never show as done a thing that waits for the owner. Show each bug that you found and fixed. If a visible change has no screenshot, say so on its slide. Draw only from facts that you have.

## Subtitles

Give each slide one short subtitle line of about ten words that says its point, from only what that slide shows. Say what the picture means; do not read its labels. Put the subtitle in a strip below the slide, with the same height on each slide and no other content. Make it small but readable at the size of the conversation.

## Render

Render one silent landscape video (mp4) with motion between the slides: make one image for each frame from the slides and join them with `ffmpeg`. Do not record a screen. Each frame is the slide, edge to edge, above its subtitle strip. Burn each subtitle into the frames of its slide.

The hold of a slide is the time that it is fully on the screen, without the motion in and out. Hold each slide long enough to read the words that it adds: at least one second for each three words. A slide adds its subtitle and each word that was not on the slide before it. The first slide adds all its words. Words inside a screenshot do not count.

Before you show the video, check the file. Look at one frame of each slide at the size of the conversation: the subtitle is readable and covers nothing. Measure each hold from the frames of the file. Count the words that each slide adds against its hold. Correct each slide that you cannot read in that time, render again and check again.
