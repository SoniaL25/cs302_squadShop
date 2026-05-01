package service

import (
	"notification-service/src/internal/dto"
	"notification-service/src/pkg"
	"log"
)

type LeaveGroupService struct {
	Emailer pkg.EmailerInterface
}

func (s LeaveGroupService) SendLeaveGroupNotification(jsonBody []byte) {
	leave, err := dto.MapJSONToLeaveGroup(jsonBody)
	if err != nil {
		log.Printf("Error mapping leave group JSON: %s", err)
		return
	}

	if leave.ReceiverEmail == "" || leave.ReceiverName == "" {
		log.Printf("Leave group parameters insufficient: %+v", leave)
		return
	}

	log.Printf("Leave group mapped for sending to email")
	s.Emailer.SendLeaveGroupNotification(*leave)
}
