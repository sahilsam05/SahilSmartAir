# SmartAir – AI Chat Log

**Student:** Sahil Samuel  
**Student number:** D00265955 
**Project:** SmartAir – Individual IoT Project  
**AI tool used:** ChatGPT (OpenAI)  
**Version:** GPT-6 (ChatGPT model used for this work)  
**Tool link:** https://chatgpt.com/  
**Period of use:** During development of the SmartAir project in 2026. 

## 1\. How I used AI

I used ChatGPT as a support tool while planning and developing SmartAir. I mainly used it when I needed an explanation, help choosing hardware, or help working through an error. I still carried out the setup and testing on my own Raspberry Pi and AWS server.

### Planning the project

At the beginning, I gave AI the assignment brief and asked it to explain the important requirements. I wanted to work through the requirements one by one and keep track of what I had completed.

I also asked for help planning which sensors to use, what the website should look like, and which tools and technologies I would need for the project.

**Examples of the type of prompts I used (reconstructed summaries, not exact quotations):**

* Explain the main requirements in my IoT assignment brief and help me make a checklist.
* Help me plan the SmartAir project, including suitable sensors, the website design and the technologies I need.

### Raspberry Pi and sensors

I asked AI which sensors would be suitable and how to connect them to the Raspberry Pi. I needed help understanding the wiring, voltage requirements and GPIO pin positions. I also asked how to install the libraries needed for each sensor.

I ran into problems with the sensor wires and voltage connections, so I used AI to help troubleshoot those issues and get the sensors working.

**Examples of the type of prompts I used (reconstructed summaries, not exact quotations):**

* Which sensors would be suitable for an indoor air-quality monitoring project?
* How do I connect the BME680 and TVOC sensors to the Raspberry Pi, including the correct GPIO pins and voltage?
* How do I install the Python libraries for these sensors?
* Help me troubleshoot the sensor wiring or connection problem shown by these errors.

### Website and coding

For the website, I asked AI to create basic HTML templates and CSS to get the pages and styling started. My use of AI for web development was mainly focused on the CSS and basic page templates.

When I got errors in my code, I asked AI for help understanding and debugging them. I also used it for simple coding issues that came up while working on the project.

**Examples of the type of prompts I used (reconstructed summaries, not exact quotations):**

* Help me create a basic HTML template for my SmartAir dashboard.
* Create simple CSS to style the dashboard.
* Explain this error in my code and help me fix it.

### MQTT and AWS

I asked AI to explain the MQTT process and help me understand how it worked in my project. I also used it for troubleshooting problems with MQTT and issues with my AWS settings and servers.

**Examples of the type of prompts I used (reconstructed summaries, not exact quotations):**

* Explain how MQTT publishing and subscribing will work in my SmartAir project.
* Help me troubleshoot the MQTT connection between my Raspberry Pi and AWS.
* Help me understand and resolve this AWS configuration or server issue.

### Web hosting and Nginx

When I was putting the website online, I used AI when I ran into problems with web hosting, configuring the server and running Nginx. I asked for troubleshooting help to work through those issues.

**Examples of the type of prompts I used (reconstructed summaries, not exact quotations):**

* Help me troubleshoot my Nginx configuration on the EC2 server.
* Explain how to configure and run Nginx for my FastAPI website.

### Security

I asked AI about free options for HTTPS/SSL certificates, and it recommended Certbot. I also asked for advice on protecting AWS certificates and keys, and on restricting access to the server and API.

**Examples of the type of prompts I used (reconstructed summaries, not exact quotations):**

* What free option can I use to set up an SSL certificate for my website?
* How can I protect my AWS certificates and private keys?
* How can I restrict access to my server and API?

## 2\. What AI produced and how I used it

AI provided explanations, suggestions, example HTML and CSS, and troubleshooting instructions. It also suggested terminal commands that I could run to investigate errors and clear problems.

I used the basic HTML templates and CSS as a starting point for the website. I used the explanations to understand topics such as MQTT, sensor wiring, Raspberry Pi GPIO pins and AWS configuration. For troubleshooting, I ran suggested commands in my terminal and used the results to work through the issues.

The prompts listed above are summaries of the kinds of questions I asked. They are not presented as exact, word-for-word copies of my original prompts. I did not keep a complete dated transcript of every prompt and response, so I have not claimed that these summaries are verbatim. The original conversation history may contain further examples.

## 3\. Work I completed without AI assistance

I did not use AI to create my system architecture diagram, hardware wiring diagram.

## 4\. Reflection on using AI

AI saved me time, especially when I was troubleshooting errors. It also helped me understand things I had not worked with much before, such as MQTT, AWS and how the sensors connect to the Raspberry Pi. Understanding the GPIO pins and the wiring was useful when setting up the hardware.

I found it helpful to have explanations and terminal commands to try when something was not working. However, the suggestions still had to be tried on my own Raspberry Pi or server to see whether they helped with the actual problem. AI was useful as a guide, but I still had to carry out the setup and work through the project myself.

