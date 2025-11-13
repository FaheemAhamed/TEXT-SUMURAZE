import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Users, Building2, Mail, Linkedin } from "lucide-react";
import "./About.css";

function About() {
  const teamMembers = [
    {
      name: "Dr. Sarah Johnson",
      role: "Lead AI Researcher",
      description: "PhD in Natural Language Processing with 10+ years of experience in transformer models and deep learning.",
      email: "sarah.j@summarysuite.com",
      linkedin: "#"
    },
    {
      name: "Michael Chen",
      role: "Senior ML Engineer",
      description: "Specializes in model optimization and deployment. Former Google AI team member with expertise in production ML.",
      email: "michael.c@summarysuite.com",
      linkedin: "#"
    },
    {
      name: "Emily Rodriguez",
      role: "NLP Research Scientist",
      description: "Expert in abstractive summarization and sequence-to-sequence models. Published researcher in BART and T5 architectures.",
      email: "emily.r@summarysuite.com",
      linkedin: "#"
    }
  ];

  return (
    <div className="about-page">
      <div className="about-container">
        {/* Header */}
        <div className="about-header">
          <h1 className="page-heading">About Us</h1>
          <p className="page-subheading">
            Meet our team and learn about our institution
          </p>
        </div>

        {/* College Section */}
        <section className="college-section">
          <Card className="college-card" data-testid="college-card">
            <CardHeader>
              <div className="college-header">
                <Building2 size={40} className="college-icon" />
                <CardTitle className="college-title">Institute of Technology & Research</CardTitle>
              </div>
            </CardHeader>
            <CardContent className="college-content">
              <p>
                The Institute of Technology & Research (ITR) is a premier educational institution dedicated to
                advancing knowledge in computer science, artificial intelligence, and machine learning. Established
                in 1985, ITR has been at the forefront of technological innovation and academic excellence.
              </p>
              <p className="mt-4">
                Our research department focuses on cutting-edge natural language processing technologies, with
                particular emphasis on transformer architectures and their applications in real-world scenarios.
                The Text Summarization project is one of many initiatives that showcase our commitment to practical
                AI solutions.
              </p>
              <div className="college-stats">
                <div className="stat-item">
                  <div className="stat-number">2,500+</div>
                  <div className="stat-label">Students</div>
                </div>
                <div className="stat-item">
                  <div className="stat-number">150+</div>
                  <div className="stat-label">Faculty</div>
                </div>
                <div className="stat-item">
                  <div className="stat-number">50+</div>
                  <div className="stat-label">Research Projects</div>
                </div>
              </div>
            </CardContent>
          </Card>
        </section>

        {/* Team Section */}
        <section className="team-section">
          <div className="team-header">
            <Users size={32} className="team-icon" />
            <h2 className="section-title">Our Team</h2>
          </div>
          <p className="team-description">
            Our diverse team of experts brings together decades of combined experience in AI, NLP, and machine learning.
          </p>
          
          <div className="team-grid">
            {teamMembers.map((member, index) => (
              <Card key={index} className="team-card" data-testid={`team-card-${index}`}>
                <CardHeader>
                  <div className="member-avatar">
                    <Users size={32} />
                  </div>
                  <CardTitle className="member-name">{member.name}</CardTitle>
                  <p className="member-role">{member.role}</p>
                </CardHeader>
                <CardContent className="member-content">
                  <p className="member-description">{member.description}</p>
                  <div className="member-links">
                    <a href={`mailto:${member.email}`} className="member-link" data-testid={`email-link-${index}`}>
                      <Mail size={18} />
                      <span>Email</span>
                    </a>
                    <a href={member.linkedin} className="member-link" data-testid={`linkedin-link-${index}`}>
                      <Linkedin size={18} />
                      <span>LinkedIn</span>
                    </a>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}

export default About;