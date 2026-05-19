from email.message import EmailMessage
import ssl
import smtplib

email_sender ="sathishveerasamy5@gmail.com"
email_password ="khxbrwdomthaijyn"

email_receiver = "sathishkumar88351@gmail.com"

subject="Read the body content"

body="""



read the subject


"""

msg=EmailMessage()

msg["From"] = email_sender
msg["To"] = email_receiver
msg["Subject"] = subject

msg.set_content(body)

context=ssl.create_default_context()

with smtplib.SMTP_SSL ("smtp.gmail.com",465,context=context) as smtp:
    
      smtp.login(email_sender,email_password)
      smtp.sendmail(email_sender,email_receiver,msg.as_string())
print("Email sent successfully")
    