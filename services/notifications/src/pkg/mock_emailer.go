package pkg

import (
	"log"
	"notification-service/src/configs"
	"notification-service/src/internal/domain"
)

type FunctionCall struct {
	FunctionName string
	Data         map[string]interface{}
}

type MockEmailer struct {
	FunctionsCalled []FunctionCall
}

func (m *MockEmailer) SetupEmailer(_ config.AppConfig) EmailerInterface {
    return m
}

func (m *MockEmailer) SendDepositNotification(deposit domain.Deposit) {
	m.FunctionsCalled = append(m.FunctionsCalled, FunctionCall{
		FunctionName: "SendDepositNotification",
		Data: map[string]interface{}{
			"ReceiverName":  deposit.ReceiverName,
			"ProductName":   deposit.ProductName,
			"Amount":        deposit.Amount,
			"ReceiverEmail": deposit.ReceiverEmail,
		},
	})
	log.Println("Mock: Deposit email sent")
}

func (m *MockEmailer) SendLeaveGroupNotification(leave domain.LeaveGroup) {
	m.FunctionsCalled = append(m.FunctionsCalled, FunctionCall{
		FunctionName: "SendLeaveGroupNotification",
		Data: map[string]interface{}{
			"ReceiverName":  leave.ReceiverName,
			"ProductName":   leave.ProductName,
			"RefundAmount":  leave.RefundAmount,
			"ReceiverEmail": leave.ReceiverEmail,
		},
	})
	log.Println("Mock: LeaveGroup email sent")
}

func (m *MockEmailer) SendDeliveryFailNotification(fail domain.DeliveryFail) {
	m.FunctionsCalled = append(m.FunctionsCalled, FunctionCall{
		FunctionName: "SendDeliveryFailNotification",
		Data: map[string]interface{}{
			"ReceiverName":  fail.ReceiverName,
			"ProductName":   fail.ProductName,
			"RefundAmount":  fail.RefundAmount,
			"OrderID":       fail.OrderID,
			"ReceiverEmail": fail.ReceiverEmail,
		},
	})
	log.Println("Mock: DeliveryFail email sent")
}

func (m *MockEmailer) SendDeliverySuccessNotification(success domain.DeliverySuccess) {
	m.FunctionsCalled = append(m.FunctionsCalled, FunctionCall{
		FunctionName: "SendDeliverySuccessNotification",
		Data: map[string]interface{}{
			"ReceiverName":  success.ReceiverName,
			"ProductName":   success.ProductName,
			"Amount":        success.Amount,
			"OrderID":       success.OrderID,
			"ReceiverEmail": success.ReceiverEmail,
		},
	})
	log.Println("Mock: DeliverySuccess email sent")
}

func (m *MockEmailer) SendTransactionFailNotification(tx domain.TransactionFail) {
	m.FunctionsCalled = append(m.FunctionsCalled, FunctionCall{
		FunctionName: "SendTransactionFailNotification",
		Data: map[string]interface{}{
			"ReceiverName":  tx.ReceiverName,
			"ProductName":   tx.ProductName,
			"Amount":        tx.Amount,
			"ReceiverEmail": tx.ReceiverEmail,
		},
	})
	log.Println("Mock: TransactionFail email sent")
}
