from QueueFlow.util.db_connection import get_connection


class SQLQueueFlowDAO:

    def test_connection(self):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("SELECT DB_NAME()")
            return cursor.fetchone()[0]
        finally:
            connection.close()

    def create_agent(self, first_name, last_name, status="Offline"):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO Agent (FirstName, LastName, Status)
                OUTPUT INSERTED.AgentID
                VALUES (?, ?, ?)
                """,
                (first_name, last_name, status)
            )
            agent_id = cursor.fetchone()[0]
            connection.commit()
            return agent_id
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_agent(self, agent_id):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT AgentID, FirstName, LastName, Status
                FROM Agent
                WHERE AgentID = ?
                """,
                (agent_id,)
            )
            row = cursor.fetchone()
            return dict(zip(
                ["agent_id", "first_name", "last_name", "status"],
                row
            )) if row else None
        finally:
            connection.close()

    def get_all_agents(self):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT AgentID, FirstName, LastName, Status
                FROM Agent
                ORDER BY AgentID
                """
            )
            columns = ["agent_id", "first_name", "last_name", "status"]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
        finally:
            connection.close()

    def update_agent_status(self, agent_id, status):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE Agent
                SET Status = ?
                WHERE AgentID = ?
                """,
                (status, agent_id)
            )
            updated = cursor.rowcount > 0
            connection.commit()
            return updated
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def delete_agent(self, agent_id):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                "DELETE FROM Agent WHERE AgentID = ?",
                (agent_id,)
            )
            deleted = cursor.rowcount > 0
            connection.commit()
            return deleted
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()


     
    def create_skill(self, skill_name):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO Skill (SkillName)
                OUTPUT INSERTED.SkillID
                VALUES (?)
                """,
                (skill_name,)
            )
            skill_id = cursor.fetchone()[0]
            connection.commit()
            return skill_id
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_skill(self, skill_id):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT SkillID, SkillName
                FROM Skill
                WHERE SkillID = ?
                """,
                (skill_id,)
            )
            row = cursor.fetchone()
            return dict(zip(["skill_id", "skill_name"], row)) if row else None
        finally:
            connection.close()

    def get_all_skills(self):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                "SELECT SkillID, SkillName FROM Skill ORDER BY SkillID"
            )
            return [
                dict(zip(["skill_id", "skill_name"], row))
                for row in cursor.fetchall()
            ]
        finally:
            connection.close()

    def update_skill(self, skill_id, skill_name):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                "UPDATE Skill SET SkillName = ? WHERE SkillID = ?",
                (skill_name, skill_id)
            )
            updated = cursor.rowcount > 0
            connection.commit()
            return updated
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def delete_skill(self, skill_id):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                "DELETE FROM Skill WHERE SkillID = ?",
                (skill_id,)
            )
            deleted = cursor.rowcount > 0
            connection.commit()
            return deleted
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()



    def assign_skill_to_agent(self, agent_id, skill_id, proficiency_level):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO AgentSkill (AgentID, SkillID, ProficiencyLevel)
                OUTPUT INSERTED.AgentSkillID
                VALUES (?, ?, ?)
                """,
                (agent_id, skill_id, proficiency_level)
            )
            agent_skill_id = cursor.fetchone()[0]
            connection.commit()
            return agent_skill_id
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_agent_skills(self, agent_id):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT a.AgentSkillID, a.AgentID, a.SkillID,
                       s.SkillName, a.ProficiencyLevel
                FROM AgentSkill a
                JOIN Skill s ON a.SkillID = s.SkillID
                WHERE a.AgentID = ?
                ORDER BY a.SkillID
                """,
                (agent_id,)
            )
            columns = [
                "agent_skill_id", "agent_id", "skill_id",
                "skill_name", "proficiency_level"
            ]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
        finally:
            connection.close()

    
    def get_all_agent_skills(self):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT AgentSkillID, AgentID, SkillID, ProficiencyLevel
                FROM AgentSkill
            """)

            rows = cursor.fetchall()

            return [
                {
                    "agent_skill_id": row[0],
                    "agent_id": row[1],
                    "skill_id": row[2],
                    "proficiency_level": row[3]
                }
                for row in rows
            ]
        finally:
            connection.close()
    
    def update_agent_skill(self, agent_skill_id, proficiency_level):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE AgentSkill
                SET ProficiencyLevel = ?
                WHERE AgentSkillID = ?
                """,
                (proficiency_level, agent_skill_id)
            )
            updated = cursor.rowcount > 0
            connection.commit()
            return updated
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def remove_agent_skill(self, agent_skill_id):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                "DELETE FROM AgentSkill WHERE AgentSkillID = ?",
                (agent_skill_id,)
            )
            deleted = cursor.rowcount > 0
            connection.commit()
            return deleted
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()


    
    def create_customer(self, first_name, last_name, tier="Standard"):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO Customer (FirstName, LastName, Tier)
                OUTPUT INSERTED.CustomerID
                VALUES (?, ?, ?)
                """,
                (first_name, last_name, tier)
            )
            customer_id = cursor.fetchone()[0]
            connection.commit()
            return customer_id
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_customer(self, customer_id):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT CustomerID, FirstName, LastName, Tier
                FROM Customer WHERE CustomerID = ?
                """,
                (customer_id,)
            )
            row = cursor.fetchone()
            return dict(zip(
                ["customer_id", "first_name", "last_name", "tier"], row
            )) if row else None
        finally:
            connection.close()

    def get_all_customers(self):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT CustomerID, FirstName, LastName, Tier
                FROM Customer ORDER BY CustomerID
                """
            )
            columns = ["customer_id", "first_name", "last_name", "tier"]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
        finally:
            connection.close()

    def update_customer_tier(self, customer_id, tier):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                "UPDATE Customer SET Tier = ? WHERE CustomerID = ?",
                (tier, customer_id)
            )
            updated = cursor.rowcount > 0
            connection.commit()
            return updated
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def delete_customer(self, customer_id):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                "DELETE FROM Customer WHERE CustomerID = ?",
                (customer_id,)
            )
            deleted = cursor.rowcount > 0
            connection.commit()
            return deleted
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()


     
    def create_request(self, customer_id, skill_id, priority=1,
                       channel="Chat", status="Queued"):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO Request
                    (CustomerID, RequiredSkillID, Priority,
                     Channel, ReceivedAt, Status)
                OUTPUT INSERTED.RequestID
                VALUES (?, ?, ?, ?, SYSUTCDATETIME(), ?)
                """,
                (customer_id, skill_id, priority, channel, status)
            )
            request_id = cursor.fetchone()[0]
            connection.commit()
            return request_id
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_request(self, request_id):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT RequestID, CustomerID, RequiredSkillID,
                       Priority, Channel, ReceivedAt, Status
                FROM Request WHERE RequestID = ?
                """,
                (request_id,)
            )
            row = cursor.fetchone()
            columns = [
                "request_id", "customer_id", "required_skill_id",
                "priority", "channel", "received_at", "status"
            ]
            return dict(zip(columns, row)) if row else None
        finally:
            connection.close()

    def get_all_requests(self):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT RequestID, CustomerID, RequiredSkillID,
                       Priority, Channel, ReceivedAt, Status
                FROM Request ORDER BY RequestID
                """
            )
            columns = [
                "request_id", "customer_id", "required_skill_id",
                "priority", "channel", "received_at", "status"
            ]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
        finally:
            connection.close()

    def update_request_status(self, request_id, status):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                "UPDATE Request SET Status = ? WHERE RequestID = ?",
                (status, request_id)
            )
            updated = cursor.rowcount > 0
            connection.commit()
            return updated
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()


     
    def create_routing_decision(self, request_id, agent_id, wait_seconds):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO RoutingDecision
                    (RequestID, AgentID, RoutedAt, WaitSeconds)
                OUTPUT INSERTED.DecisionID
                VALUES (?, ?, SYSUTCDATETIME(), ?)
                """,
                (request_id, agent_id, wait_seconds)
            )
            decision_id = cursor.fetchone()[0]
            connection.commit()
            return decision_id
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_routing_decision(self, decision_id):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT DecisionID, RequestID, AgentID, RoutedAt, WaitSeconds
                FROM RoutingDecision
                WHERE DecisionID = ?
                """,
                (decision_id,)
            )
            row = cursor.fetchone()
            columns = [
                "decision_id", "request_id", "agent_id",
                "routed_at", "wait_seconds"
            ]
            return dict(zip(columns, row)) if row else None
        finally:
            connection.close()

    def get_all_routing_decisions(self):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT DecisionID, RequestID, AgentID, RoutedAt, WaitSeconds
                FROM RoutingDecision ORDER BY DecisionID
                """
            )
            columns = [
                "decision_id", "request_id", "agent_id",
                "routed_at", "wait_seconds"
            ]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
        finally:
            connection.close()

    def update_routing_wait(self, decision_id, wait_seconds):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE RoutingDecision
                SET WaitSeconds = ?
                WHERE DecisionID = ?
                """,
                (wait_seconds, decision_id)
            )
            updated = cursor.rowcount > 0
            connection.commit()
            return updated
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def delete_routing_decision(self, decision_id):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                "DELETE FROM RoutingDecision WHERE DecisionID = ?",
                (decision_id,)
            )
            deleted = cursor.rowcount > 0
            connection.commit()
            return deleted
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()


        
    def save_assignment(self, request_id, agent_id, wait_seconds):
        connection = get_connection()

        try:
            cursor = connection.cursor()

            # Update request status
            cursor.execute(
                """
                UPDATE Request
                SET Status = 'Assigned'
                WHERE RequestID = ?
                AND Status IN ('Queued', 'Escalated')
                """,
                (request_id,)
            )

            if cursor.rowcount != 1:
                raise ValueError(
                    f"Request {request_id} is not available for assignment."
                )

            # Update agent status
            cursor.execute(
                """
                UPDATE Agent
                SET Status = 'Busy'
                WHERE AgentID = ?
                AND Status = 'Available'
                """,
                (agent_id,)
            )

            if cursor.rowcount != 1:
                raise ValueError(
                    f"Agent {agent_id} is not available."
                )

            # Insert routing decision
            cursor.execute(
                """
                INSERT INTO RoutingDecision
                    (RequestID, AgentID, RoutedAt, WaitSeconds)
                OUTPUT INSERTED.DecisionID
                VALUES (?, ?, SYSUTCDATETIME(), ?)
                """,
                (request_id, agent_id, wait_seconds)
            )

            decision_id = cursor.fetchone()[0]

            connection.commit()
            return decision_id

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def complete_assignment(self, request_id, agent_id):
        connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                UPDATE Request
                SET Status = 'Completed'
                WHERE RequestID = ?
                AND Status = 'Assigned'
            """, (request_id,))

            if cursor.rowcount != 1:
                raise ValueError(
                    f"Request {request_id} is not currently assigned."
                )

            cursor.execute("""
                UPDATE Agent
                SET Status = 'Available'
                WHERE AgentID = ?
                AND Status = 'Busy'
            """, (agent_id,))

            if cursor.rowcount != 1:
                raise ValueError(
                    f"Agent {agent_id} is not currently busy."
                )

            connection.commit()
            return True

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()
        
    def save_escalation(self, request_id, new_priority):
        connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                UPDATE Request
                SET Priority = ?,
                    Status = 'Escalated'
                WHERE RequestID = ?
                AND Status IN ('Queued', 'Escalated')
            """, (new_priority, request_id))

            if cursor.rowcount != 1:
                raise ValueError(
                    f"Request {request_id} cannot be escalated."
                )

            connection.commit()
            return True

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()
