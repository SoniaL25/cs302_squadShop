package pkg

import (
	"bytes"
	"fmt"
	"html/template"
	"log"
	"net/smtp"
	"notification-service/src/configs"
	"notification-service/src/internal/domain"
)

type Emailer struct {
	Config config.AppConfig
	Auth   smtp.Auth
}

type EmailerInterface interface {
	SetupEmailer(config config.AppConfig) EmailerInterface
	SendDepositNotification(deposit domain.Deposit)
	SendLeaveGroupNotification(leave domain.LeaveGroup)
	SendDeliveryFailNotification(fail domain.DeliveryFail)
	SendDeliverySuccessNotification(success domain.DeliverySuccess)
	SendTransactionFailNotification(fail domain.TransactionFail)
}

func (emailer *Emailer) SetupEmailer(config config.AppConfig) EmailerInterface {
	auth := smtp.PlainAuth(
		config.EmailIdentity,
		config.EmailAddress,
		config.EmailPassword,
		config.SMTPServer,
	)

	emailer.Auth = auth
	emailer.Config = config
	return emailer
}

// --- Deposit Email ---
func (emailer Emailer) SendDepositNotification(deposit domain.Deposit) {
	emailData := domain.DepositEmailData{
		ReceiverName: deposit.ReceiverName,
		Amount:       fmt.Sprintf("%.2f", deposit.Amount),
		ProductName:  deposit.ProductName,
	}

	tmpl, err := template.ParseFiles("src/templates/deposit.html")
	if err != nil {
		log.Printf("Error parsing Deposit template: %v", err)
		return
	}

	var body bytes.Buffer
	if err := tmpl.Execute(&body, emailData); err != nil {
		log.Printf("Error executing Deposit template: %v", err)
		return
	}

	sendMail(emailer, deposit.ReceiverEmail, "[Group Buy] Deposit Received", body.String())
}

// --- Leave Group Email ---
func (emailer Emailer) SendLeaveGroupNotification(leave domain.LeaveGroup) {
	emailData := domain.LeaveGroupEmailData{
		ReceiverName: leave.ReceiverName,
		RefundAmount: fmt.Sprintf("%.2f", leave.RefundAmount),
		ProductName:  leave.ProductName,
	}

	tmpl, err := template.ParseFiles("src/templates/leave_group.html")
	if err != nil {
		log.Printf("Error parsing Leave Group template: %v", err)
		return
	}

	var body bytes.Buffer
	if err := tmpl.Execute(&body, emailData); err != nil {
		log.Printf("Error executing Leave Group template: %v", err)
		return
	}

	sendMail(emailer, leave.ReceiverEmail, "[Group Buy] You Left the Group", body.String())
}

// --- Delivery Fail Email ---
func (emailer Emailer) SendDeliveryFailNotification(fail domain.DeliveryFail) {
	emailData := domain.DeliveryFailEmailData{
		ReceiverName: fail.ReceiverName,
		RefundAmount: fmt.Sprintf("%.2f", fail.RefundAmount),
		OrderID:      fail.OrderID,
		ProductName:  fail.ProductName,
	}

	tmpl, err := template.ParseFiles("src/templates/delivery_fail.html")
	if err != nil {
		log.Printf("Error parsing Delivery Fail template: %v", err)
		return
	}

	var body bytes.Buffer
	if err := tmpl.Execute(&body, emailData); err != nil {
		log.Printf("Error executing Delivery Fail template: %v", err)
		return
	}

	sendMail(emailer, fail.ReceiverEmail, "[Group Buy] Delivery Failed - Refund Processed", body.String())
}

// --- Delivery Success Email ---
func (emailer Emailer) SendDeliverySuccessNotification(success domain.DeliverySuccess) {
	emailData := domain.DeliverySuccessEmailData{
		ReceiverName: success.ReceiverName,
		Amount:       fmt.Sprintf("%.2f", success.Amount),
		OrderID:      success.OrderID,
		ProductName:  success.ProductName,
	}

	tmpl, err := template.ParseFiles("src/templates/delivery_success.html")
	if err != nil {
		log.Printf("Error parsing Delivery Success template: %v", err)
		return
	}

	var body bytes.Buffer
	if err := tmpl.Execute(&body, emailData); err != nil {
		log.Printf("Error executing Delivery Success template: %v", err)
		return
	}

	sendMail(emailer, success.ReceiverEmail, "[Group Buy] Delivery Confirmed - Payment Released", body.String())
}

// --- Transaction Fail Email ---
func (emailer Emailer) SendTransactionFailNotification(fail domain.TransactionFail) {
	emailData := domain.TransactionFailEmailData{
		ReceiverName: fail.ReceiverName,
		Amount:       fmt.Sprintf("%.2f", fail.Amount),
		ProductName:  fail.ProductName,
	}

	tmpl, err := template.ParseFiles("src/templates/transaction_fail.html")
	if err != nil {
		log.Printf("Error parsing Transaction Fail template: %v", err)
		return
	}

	var body bytes.Buffer
	if err := tmpl.Execute(&body, emailData); err != nil {
		log.Printf("Error executing Transaction Fail template: %v", err)
		return
	}

	sendMail(emailer, fail.ReceiverEmail, "[Group Buy] Transaction Failed", body.String())
}

// --- shared function to send mail ---
func sendMail(emailer Emailer, to, subject, body string) {
	msg := "MIME-Version: 1.0\r\n" +
		"Content-Type: text/html; charset=\"utf-8\"\r\n" +
		"Subject: " + subject + "\r\n" +
		"\r\n" + body

	emailAddress := fmt.Sprintf("%s:%s", emailer.Config.SMTPServer, emailer.Config.SMTPPort)

	// Debug log: before sending
	log.Printf("[DEBUG] Preparing to send email via %s", emailAddress)
	log.Printf("[DEBUG] From: %s | To: %s | Subject: %s", emailer.Config.EmailAddress, to, subject)

	// Try to send email
	err := smtp.SendMail(
		emailAddress,
		emailer.Auth,
		emailer.Config.EmailAddress,
		[]string{to},
		[]byte(msg),
	)

	if err != nil {
		log.Printf("[ERROR] Sending email to %s failed: %v", to, err)
	} else {
		log.Printf("[DEBUG] Successfully sent email to %s with subject: %s", to, subject)
	}
}

