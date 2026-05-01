package service_test

import (
	"encoding/json"
	"notification-service/src/internal/domain"
	"notification-service/src/internal/service"
	"notification-service/src/pkg"
	"testing"

	"github.com/stretchr/testify/assert"
)

func TestLeaveGroupService_HappyPath(t *testing.T) {
	mockEmailer := &pkg.MockEmailer{}
	svc := service.LeaveGroupService{Emailer: mockEmailer}

	leave := domain.LeaveGroup{
		RefundAmount:  10.0,
		ReceiverEmail: "dan@example.com",
		ReceiverName:  "Dan",
		ProductName:   "Headphones",
	}
	body, _ := json.Marshal(leave)

	svc.SendLeaveGroupNotification(body)

	assert.Equal(t, 1, len(mockEmailer.FunctionsCalled))
	assert.Equal(t, "SendLeaveGroupNotification", mockEmailer.FunctionsCalled[0].FunctionName)
}

func TestLeaveGroupService_InvalidJSON(t *testing.T) {
	mockEmailer := &pkg.MockEmailer{}
	svc := service.LeaveGroupService{Emailer: mockEmailer}

	body := []byte("{invalid-json}")

	svc.SendLeaveGroupNotification(body)

	assert.Equal(t, 0, len(mockEmailer.FunctionsCalled))
}

func TestLeaveGroupService_MissingFields(t *testing.T) {
	mockEmailer := &pkg.MockEmailer{}
	svc := service.LeaveGroupService{Emailer: mockEmailer}

	leave := domain.LeaveGroup{
		RefundAmount: 10.0,
		// Missing ReceiverEmail and ReceiverName
	}
	body, _ := json.Marshal(leave)

	svc.SendLeaveGroupNotification(body)

	assert.Equal(t, 0, len(mockEmailer.FunctionsCalled))
}
