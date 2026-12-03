using OpenQA.Selenium;
using OpenQA.Selenium.Support.UI;

namespace QualityLab.Tests;

public sealed class WorkspacePage(IWebDriver driver)
{
    private readonly WebDriverWait _wait = new(driver, TimeSpan.FromSeconds(12));
    public void Ready() => _wait.Until(d => d.FindElements(By.CssSelector("body[data-ready=true]")).Count == 1);
    private IWebElement Find(By by) => _wait.Until(d => d.FindElements(by).FirstOrDefault(e => e.Displayed))!;
    public void Fill(string id, string value)
    {
        var e = Find(By.Id("field-" + id));
        e.Clear();
        if (value.Length > 0) e.SendKeys(value);
    }
    public void Select(string id, string value)
    {
        new SelectElement(Find(By.Id(id))).SelectByValue(value);
        Ready();
    }
    private static By Button(string name) => By.XPath($"//button[@aria-label='{name}' or (not(@aria-label) and normalize-space(.)='{name}')]");
    public void Click(string name)
    {
        Find(Button(name)).Click();
        Ready();
    }
    public void Nav(string page)
    {
        Find(By.CssSelector($"[data-page='{page}']")).Click();
        Ready();
    }
    public void Login(string user, string pass)
    {
        Fill("username",user);
        Fill("password",pass);
        Click("Sign in");
    }
    public void Add(string name) => Click("Add " + name + " to cart");
    public void AddTask(string title, string description = "", string priority = "normal")
    {
        Fill("title",title);
        Fill("description",description);
        Select("priority",priority);
        Click("Add task");
    }
    public string Heading => Find(By.CssSelector("#view h2")).Text;
    public string Error => Find(By.Id("error")).Text;
    public string Text => Find(By.Id("view")).Text;
    public int Badge => int.Parse(Find(By.Id("cart-count")).Text);
    public string[] Titles(string kind) => driver.FindElements(By.CssSelector($"[data-{kind}] h3")).Select(e=>e.Text).ToArray();
    public int[] Prices => driver.FindElements(By.CssSelector("[data-testid=price]")).Select(e=>(int)(decimal.Parse(e.Text.TrimStart('$'),System.Globalization.CultureInfo.InvariantCulture)*100)).ToArray();
    public string Value(string id) => Find(By.Id("field-"+id)).GetDomProperty("value");
    public bool NavigationVisible => driver.FindElement(By.Id("nav")).Displayed;
    public void Refresh()
    {
        driver.Navigate().Refresh();
        Ready();
    }
    public void Checkout(string customer="Test Customer", string postal="6000")
    {
        Fill("customer",customer);
        Fill("postal_code",postal);
        Click("Place order");
    }
}
